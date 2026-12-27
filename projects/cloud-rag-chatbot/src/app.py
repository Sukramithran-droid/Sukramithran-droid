"""AWS Lambda chatbot: retrieves passages from .txt files in S3 and answers with Bedrock."""
import json
import os
import re

MAX_QUESTION = 1000


def words(text):
    return set(re.findall(r"\w+", text.lower()))


def load_chunks(s3, bucket, size=800):
    chunks = []
    for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket):
        for item in page.get("Contents", []):
            if not item["Key"].endswith(".txt"):
                continue
            body = s3.get_object(Bucket=bucket, Key=item["Key"])["Body"].read()
            text = body.decode("utf-8")
            chunks += [(item["Key"], text[i:i + size]) for i in range(0, len(text), size - 100)]
    return chunks


def retrieve(question, chunks, k=4):
    query = words(question)
    scored = [(len(query & words(text)), source, text) for source, text in chunks]
    scored = [s for s in scored if s[0] > 0]
    return sorted(scored, key=lambda s: s[0], reverse=True)[:k]


def answer(question, s3, bedrock, bucket, model_id):
    hits = retrieve(question, load_chunks(s3, bucket))
    if not hits:
        return {"answer": "I could not find this in the documents.", "sources": []}
    context = "\n\n".join(f"[{source}] {text}" for _, source, text in hits)
    response = bedrock.converse(
        modelId=model_id,
        system=[{"text": "Answer only from the context and cite file names in brackets."}],
        messages=[{"role": "user", "content": [
            {"text": f"Context:\n{context}\n\nQuestion: {question}"}]}],
        inferenceConfig={"maxTokens": 500},
    )
    return {"answer": response["output"]["message"]["content"][0]["text"],
            "sources": sorted({source for _, source, _ in hits})}


def handler(event, context):
    import boto3

    try:
        question = json.loads(event.get("body") or "{}")["question"].strip()
    except (ValueError, KeyError, TypeError, AttributeError):
        question = ""
    if not question or len(question) > MAX_QUESTION:
        return {"statusCode": 400, "body": json.dumps({"error": "Send a short question."})}
    result = answer(question, boto3.client("s3"), boto3.client("bedrock-runtime"),
                    os.environ["DOCS_BUCKET"], os.environ["MODEL_ID"])
    return {"statusCode": 200, "body": json.dumps(result)}
