# Cloud RAG Chatbot (AWS)
Lambda reads `.txt` files from S3, picks passages by keyword overlap, and asks a
Bedrock model to answer with file citations.

## Deploy
Needs an AWS account, the AWS SAM CLI and Bedrock model access.
**This can incur charges.** Set a budget alert first.

    sam build
    sam deploy --guided
    aws s3 cp docs/ s3://<Bucket output>/ --recursive

The URL requires AWS-signed requests, so it is not open to the public:

    curl --aws-sigv4 "aws:amz:<region>:lambda" --user "$AWS_ACCESS_KEY_ID:$AWS_SECRET_ACCESS_KEY" \
      -d '{"question":"..."}' <Url output>

Temporary credentials also need an `x-amz-security-token` header.
Remove everything with `sam delete` (empty the bucket first).

## Test
    python -m unittest

## Results
Not measured yet.
