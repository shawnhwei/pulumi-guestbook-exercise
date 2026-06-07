import pulumi
import pulumi_kubernetes as k8s
import base64
import guestbook

monitoring_ns = k8s.core.v1.Namespace(
	"monitoring-ns",
	metadata=k8s.meta.v1.ObjectMetaArgs(
		name="guestbook-monitoring",
	),
)

prometheus_stack = k8s.helm.v3.Release(
	"prometheus-stack",
	chart="kube-prometheus-stack",
	namespace=monitoring_ns.metadata.name,
	repository_opts={
		"repo": "https://prometheus-community.github.io/helm-charts",
	},
	version="86.2.0",
	values={
		"fullnameOverride": "prometheus",
		"alertmanager": {"enabled": False},
		"grafana": {
			"fullnameOverride": "grafana",
			"enabled": True,
			"service": {"type": "LoadBalancer", "port": 3000},
		},
		"kubeStateMetrics": {"fullnameOverride": "kube-state-metrics", "enabled": True},
		"nodeExporter": {"enabled": False},
		"prometheus": {"enabled": True},
	},
)

grafana_service_id = pulumi.Output.concat(prometheus_stack.namespace, "/", "grafana")
grafana_service = k8s.core.v1.Service.get("grafana-service", id=grafana_service_id)
grafana_url = pulumi.Output.concat(
	"http://",
	grafana_service.status.load_balancer.ingress[0].ip,
	":",
	grafana_service.spec.ports[0].port.apply(str),
)

grafana_secret_id = pulumi.Output.concat(prometheus_stack.namespace, "/", "grafana")
grafana_secret = k8s.core.v1.Secret.get("grafana-secret-lookup", id=grafana_secret_id)
admin_user, admin_password = (
	pulumi.Output.unsecret(
		grafana_secret.data.apply(
			lambda d: base64.b64decode(d.get("admin-user")).decode("utf-8")
		)
	),
	pulumi.Output.unsecret(
		grafana_secret.data.apply(
			lambda d: base64.b64decode(d.get("admin-password")).decode("utf-8")
		)
	),
)

pulumi.export("grafana_url", grafana_url)
pulumi.export("grafana_admin_user", admin_user)
pulumi.export("grafana_admin_pass", admin_password)
