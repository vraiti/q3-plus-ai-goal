#!/bin/bash
# This script was primarily AI-generated.
set -exuo pipefail

subscription-manager register --org=11009103 --activationkey=vraiti-generic

dnf install -y lvm2
pvcreate /dev/vdb
vgcreate rhel /dev/vdb

dnf install -y firewalld
systemctl start firewalld
firewall-cmd --permanent --zone=trusted --add-source=10.42.0.0/16
firewall-cmd --permanent --zone=trusted --add-source=169.254.169.1
firewall-cmd --reload

subscription-manager repos \
	--enable rhocp-4.19-for-rhel-9-x86_64-rpms \
	--enable fast-datapath-for-rhel-9-x86_64-rpms

subscription-manager release --set=9.6

dnf install -y microshift

cp pull-secret.json /etc/crio/openshift-pull-secret
chown root:root /etc/crio/openshift-pull-secret
chmod 600 /etc/crio/openshift-pull-secret

systemctl start microshift
systemctl enable microshift

mkdir -p $HOME/.kube
ln /var/lib/microshift/resources/kubeadmin/kubeconfig $HOME/.kube/config
