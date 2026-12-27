# Autoscaling Kubernetes App
A FastAPI service that scales from 1 to 6 pods on CPU load.

## Run (minikube)
    minikube start
    minikube addons enable metrics-server
    minikube image build -t autoscale-demo:1.0 .
    kubectl apply -f k8s/app.yaml
    minikube service autoscale-demo --url

Use the printed URL:

    python load_test.py "<service-url>/work"
    kubectl get hpa autoscale-demo --watch

## Results
Not measured yet.
