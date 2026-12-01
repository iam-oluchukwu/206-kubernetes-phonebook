# Kubernetes Microservice Phonebook

Course project 206 from the Ondia AWS and DevOps archive. Two Flask services share MySQL on Kubernetes. The management service adds, updates, and deletes contacts. The search service reads contacts by name. Both images use the same code and are configured for their respective roles by Kubernetes.

## Run locally

Use a local Kubernetes cluster with a default StorageClass and Docker. These commands use kind.

```sh
kind create cluster --name phonebook
docker build -t phonebook-manage:local -t phonebook-search:local .
kind load docker-image --name phonebook phonebook-manage:local phonebook-search:local

kubectl create namespace phonebook
kubectl -n phonebook create secret generic phonebook-db \
  --from-literal=MYSQL_DATABASE=phonebook \
  --from-literal=MYSQL_USER=phonebook \
  --from-literal="MYSQL_PASSWORD=$(openssl rand -hex 24)" \
  --from-literal="MYSQL_ROOT_PASSWORD=$(openssl rand -hex 24)"
kubectl -n phonebook apply -k k8s
kubectl -n phonebook rollout status statefulset/mysql
kubectl -n phonebook rollout status deployment/phonebook-manage
kubectl -n phonebook rollout status deployment/phonebook-search
```

Open two terminals and start the port forwards.

```sh
kubectl -n phonebook port-forward service/phonebook-manage 30001:8080
kubectl -n phonebook port-forward service/phonebook-search 30002:8080
```

Open `http://localhost:30001` to add or edit a sample contact, then search for it at `http://localhost:30002`. Delete it in the management UI and verify that it disappears from search. To check persistence, add a second contact, run `kubectl -n phonebook delete pod mysql-0`, wait for the replacement to become ready, then search again.

To run on AWS, use a Kubernetes cluster with a working storage provisioner, publish both tagged images to a registry reachable from the cluster, and substitute those image references in the manifests. For a demo, access the UI over Kubernetes port-forward. This app has no user authentication, so keep its endpoints restricted to the lab.

Delete the demo cluster with `kind delete cluster --name phonebook` when you finish. This also removes the demo data.
