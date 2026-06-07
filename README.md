# Pulumi Guestbook Exercise

### Requirements
- Desired Kubernetes context configured and activated in your local kubeconfig. Should have a working default LoadBalancer class configured.
- Pulumi + Python 3.x + Pip OR Nix installed in your local environment

### Deployment
1. Clone the repository and enter the directory
2. If using Nix, run:
```
$ nix-shell
$ pipenv install
```
Otherwise, optionally create a virtualenv, then:
```
$ pip install -r requirements.txt
```
3. Create a new Pulumi stack
```
$ pulumi stack init
```
4. Deploy
```
$ pulumi up
````
The Grafana URL and login should be shown in the outputs. If you need to view it again:
```
$ pulumi stack output
````
5. To verify that Prometheus is collecting Guestbook related pod metrics:
```
# Expose Prometheus UI
$ kubectl patch svc prometheus-prometheus -p '{"spec": {"type": "LoadBalancer"}}' -n guestbook-monitoring

# Wait for the LoadBalancer IP to be assigned
$ kubectl get svc prometheus-prometheus -n guestbook-monitoring -w
```
Open the Prometheus UI using port 9090 at the LoadBalancer IP. Then, run the following query:

`kube_deployment_status_replicas_available{deployment=~"frontend-.*", namespace="guestbook"} > 0`

We should have 1 result with a value of 3.0.