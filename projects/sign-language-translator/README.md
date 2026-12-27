# Sign Language Translation Web App
MediaPipe tracks your hand in the browser; a small PyTorch network classifies
the pose. It recognizes **static, one-hand signs that you record yourself**, not
full sign language sentences or motion signs.

    pip install -r requirements.txt
    uvicorn app:app
    # open http://127.0.0.1:8000, record many samples for each sign
    python train.py
    # restart the server

Recorded samples from one session can look very alike, so held-out accuracy may
be optimistic. Test with new people and lighting. Run locally only: there is no login.

## Results
Not measured yet.
