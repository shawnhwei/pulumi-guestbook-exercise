import pulumi
import pulumi_kubernetes as k8s

guestbook_ns = k8s.core.v1.Namespace(
	"guestbook-ns", metadata=k8s.meta.v1.ObjectMetaArgs(name="guestbook")
)

#
# REDIS LEADER
#

redis_leader_labels = {"app": "redis-leader"}
redis_leader_deployment = k8s.apps.v1.Deployment(
	"redis-leader",
	spec=k8s.apps.v1.DeploymentSpecArgs(
		selector=k8s.meta.v1.LabelSelectorArgs(match_labels=redis_leader_labels),
		template=k8s.core.v1.PodTemplateSpecArgs(
			metadata=k8s.meta.v1.ObjectMetaArgs(
				namespace=guestbook_ns.metadata.name, labels=redis_leader_labels
			),
			spec=k8s.core.v1.PodSpecArgs(
				containers=[
					k8s.core.v1.ContainerArgs(
						name="redis-leader",
						image="redis",
						resources=k8s.core.v1.ResourceRequirementsArgs(
							requests={"cpu": "100m", "memory": "100Mi"}
						),
						ports=[k8s.core.v1.ContainerPortArgs(container_port=6379)],
					)
				],
			),
		),
	),
)

redis_leader_service = k8s.core.v1.Service(
	"redis-leader",
	metadata=k8s.meta.v1.ObjectMetaArgs(
		namespace=guestbook_ns.metadata.name,
		name="redis-leader",
		labels=redis_leader_deployment.metadata.labels,
	),
	spec=k8s.core.v1.ServiceSpecArgs(
		ports=[k8s.core.v1.ServicePortArgs(port=6379, target_port=6379)],
		selector=redis_leader_deployment.spec.template.metadata.labels,
	),
)

#
# REDIS REPLICA
#

redis_replica_labels = {"app": "redis-replica"}
redis_replica_deployment = k8s.apps.v1.Deployment(
	"redis-replica",
	spec=k8s.apps.v1.DeploymentSpecArgs(
		selector=k8s.meta.v1.LabelSelectorArgs(match_labels=redis_replica_labels),
		template=k8s.core.v1.PodTemplateSpecArgs(
			metadata=k8s.meta.v1.ObjectMetaArgs(
				namespace=guestbook_ns.metadata.name, labels=redis_replica_labels
			),
			spec=k8s.core.v1.PodSpecArgs(
				containers=[
					k8s.core.v1.ContainerArgs(
						name="replica",
						image="pulumi/guestbook-redis-replica",
						resources=k8s.core.v1.ResourceRequirementsArgs(
							requests={"cpu": "100m", "memory": "100Mi"}
						),
						env=[
							k8s.core.v1.EnvVarArgs(name="GET_HOSTS_FROM", value="dns")
						],
						ports=[k8s.core.v1.ContainerPortArgs(container_port=6379)],
					)
				],
			),
		),
	),
)

redis_replica_service = k8s.core.v1.Service(
	"redis-replica",
	metadata=k8s.meta.v1.ObjectMetaArgs(
		namespace=guestbook_ns.metadata.name,
		name="redis-replica",
		labels=redis_replica_deployment.metadata.labels,
	),
	spec=k8s.core.v1.ServiceSpecArgs(
		ports=[k8s.core.v1.ServicePortArgs(port=6379, target_port=6379)],
		selector=redis_replica_deployment.spec.template.metadata.labels,
	),
)

#
# FRONTEND
#

frontend_labels = {"app": "frontend"}
frontend_deployment = k8s.apps.v1.Deployment(
	"frontend",
	spec=k8s.apps.v1.DeploymentSpecArgs(
		selector=k8s.meta.v1.LabelSelectorArgs(match_labels=frontend_labels),
		replicas=3,
		template=k8s.core.v1.PodTemplateSpecArgs(
			metadata=k8s.meta.v1.ObjectMetaArgs(
				namespace=guestbook_ns.metadata.name, labels=frontend_labels
			),
			spec=k8s.core.v1.PodSpecArgs(
				containers=[
					k8s.core.v1.ContainerArgs(
						name="frontend",
						image="pulumi/guestbook-php-redis",
						resources=k8s.core.v1.ResourceRequirementsArgs(
							requests={"cpu": "100m", "memory": "100Mi"}
						),
						env=[
							k8s.core.v1.EnvVarArgs(name="GET_HOSTS_FROM", value="dns")
						],
						ports=[k8s.core.v1.ContainerPortArgs(container_port=80)],
					)
				],
			),
		),
	),
)

frontend_service = k8s.core.v1.Service(
	"frontend",
	metadata=k8s.meta.v1.ObjectMetaArgs(
		namespace=guestbook_ns.metadata.name,
		labels=frontend_deployment.metadata.labels,
		name="frontend",
	),
	spec=k8s.core.v1.ServiceSpecArgs(
		type="LoadBalancer",
		ports=[k8s.core.v1.ServicePortArgs(port=8889, target_port=80)],
		selector=frontend_deployment.spec.template.metadata.labels,
	),
)
frontend_url = pulumi.Output.concat(
	"http://",
	frontend_service.status.load_balancer.ingress[0].ip,
	":",
	frontend_service.spec.ports[0].port.apply(str),
)

pulumi.export("frontend_url", frontend_url)
