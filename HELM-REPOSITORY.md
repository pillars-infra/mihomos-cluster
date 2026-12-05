# Public HTTP Helm distribution

Artifact Hub tracks this product's public Helm repository at
`https://pillars-infra.github.io/mihomos-cluster`. It retains the same Artifact
Hub repository ID and every published chart version. The initial HTTP archive
is the exact `0.1.1` OCI archive, verified by SHA256; it is not repackaged.
The original `oci://ghcr.io/re8ch/charts/mihomos-cluster` remains available for
existing consumers. No runtime image, chart version or installed cluster is
changed by adding this distribution channel.

```sh
helm repo add mihomos-cluster https://pillars-infra.github.io/mihomos-cluster
helm repo update mihomos-cluster
helm pull mihomos-cluster/mihomos-cluster --version 0.1.1
```

The `Helm HTTP repository` workflow synchronizes already published OCI archives
without dropping the earlier index or archives. It requires the reviewed
version, public OCI repository and **archive** SHA256 (not the OCI manifest
digest). It never repackages a chart or builds runtime images. Keep the normal
code and cluster acceptance process before publishing new chart versions.

The OCI publisher must call this reusable workflow **after** publishing its
exact archive, or a maintainer can run it explicitly:

```sh
gh workflow run helm-pages.yml --repo pillars-infra/mihomos-cluster \
  -f version=VERSION -f archive_sha256=ARCHIVE_SHA256 \
  -f oci_repository=oci://ghcr.io/pillars-infra/charts/mihomos-cluster
```

Legacy versions select `oci://ghcr.io/re8ch/charts/mihomos-cluster` instead.
This repository previously had no OCI release workflow; adding this mirror does
not claim to create one. For a future publisher, add a job with
`uses: ./.github/workflows/helm-pages.yml` and the three inputs above, after its
OCI publication job. Do not rebuild the same version independently for HTTP,
because gzip packaging can change bytes. Check the mirror run and public pull
as part of every release, rather than leaving the HTTP index at its initial
version.

For local maintenance, first fetch the existing `gh-pages` branch into a clean
directory and keep its complete `index.yaml` and archives. Then run:

```sh
python3 scripts/update_helm_pages.py --pages pages \
  --archive /reviewed/mihomos-cluster-VERSION.tgz=ARCHIVE_SHA256 \
  --base-url https://pillars-infra.github.io/mihomos-cluster \
  --metadata artifacthub-repo.yml
```

The helper requires Helm with `repo index --json`. Its JSON index is valid YAML
for Helm and Artifact Hub. It rejects an archive hash mismatch, a changed digest
for an existing version, a missing older version and an unexpected chart name.
Identical replay preserves the existing index entry and archive bytes. Never
regenerate a repository from only the newest archive: keep all historical
versions. The workflow serializes publication to prevent concurrent index loss.

After publication, check every current index URL and download the selected
archive to compare its digest. In Artifact Hub, changing a registered URL or
successfully checking transport alone does not prove the tracker processed the
repository. Record a fresh `last_tracking_ts` and absence of
`last_tracking_errors`; search responses may be cached for an hour.
