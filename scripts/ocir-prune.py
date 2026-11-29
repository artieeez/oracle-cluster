#!/usr/bin/env python3
"""Prune old OCIR images while keeping every image a kept tag still needs.

Each `docker buildx` push creates one tagged OCI index plus untagged children (the platform
image and a build attestation). Deleting an "untagged" image blindly can break a tagged one, so
this script resolves each kept index's children through the registry and keeps those too.

Kept per repository:
  - tags passed with --keep (e.g. the ones deployed: repo:tag)
  - pointer tags: latest, staging-latest (plus any --pin repo:tag)
  - the N most recent tagged pushes (--recent, default 3)
  - every child manifest of the above
Everything else in the listed repositories is deleted.

Dry-run by default; pass --apply to delete.

  scripts/ocir-prune.py --compartment <tenancy-ocid> --keep-file inuse.txt \
      --repos coding-box cf-server cf-dashboard home sitio-rails ddia-labs pi-cloud-base \
      --pin pi-cloud-base:ruby-4.0.5-7 [--apply]

Needs: the oci CLI, and `docker login vcp.ocir.io` (manifests are read with
`docker buildx imagetools inspect --raw`).
"""
import argparse
import json
import subprocess
from collections import defaultdict

REGISTRY = "vcp.ocir.io"
POINTER_TAGS = {"latest", "staging-latest"}


def sh(*args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout


def list_images(compartment):
    out = sh("oci", "artifacts", "container", "image", "list", "--compartment-id", compartment,
             "--all", "--output", "json")
    return json.loads(out)["data"]["items"]


def namespace():
    return json.loads(sh("oci", "os", "ns", "get"))["data"]


def children(ns, repo, digest):
    raw = sh("docker", "buildx", "imagetools", "inspect", "--raw", f"{REGISTRY}/{ns}/{repo}@{digest}")
    return {m["digest"] for m in json.loads(raw).get("manifests", [])}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--compartment", required=True)
    ap.add_argument("--repos", nargs="+", required=True)
    ap.add_argument("--keep-file", help="lines of repo:tag to keep")
    ap.add_argument("--pin", nargs="*", default=[], help="extra repo:tag to keep")
    ap.add_argument("--recent", type=int, default=3)
    ap.add_argument("--only-pins", nargs="*", default=[],
                    help="repos where only --pin tags are kept (no recent, no pointer tags)")
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()

    keep_tags = defaultdict(set)
    for line in (open(a.keep_file).read().split() if a.keep_file else []) + a.pin:
        repo, tag = line.split(":", 1)
        keep_tags[repo].add(tag)

    ns = namespace()
    by_repo = defaultdict(list)
    for img in list_images(a.compartment):
        by_repo[img["repository-name"]].append(img)

    to_delete = []
    for repo in a.repos:
        imgs = by_repo.get(repo, [])
        if not imgs:
            print(f"{repo}: no images")
            continue
        tagged = [i for i in imgs if i.get("version")]
        keep_digests = {i["digest"] for i in tagged if i["version"] in keep_tags[repo]}
        if repo not in a.only_pins:
            keep_digests |= {i["digest"] for i in tagged if i["version"] in POINTER_TAGS}
            recent = []
            for i in sorted(tagged, key=lambda i: i["time-created"], reverse=True):
                if i["digest"] not in recent:
                    recent.append(i["digest"])
            keep_digests |= set(recent[: a.recent])
        missing = keep_tags[repo] - {i["version"] for i in tagged}
        if missing:
            raise SystemExit(f"{repo}: tags to keep not found in OCIR: {sorted(missing)}; aborting")
        if not keep_digests:
            raise SystemExit(f"{repo}: nothing would be kept; aborting")
        for d in list(keep_digests):
            keep_digests |= children(ns, repo, d)

        seen = set()
        doomed = []
        for i in imgs:
            if i["digest"] in keep_digests or i["id"] in seen:
                continue
            seen.add(i["id"])
            doomed.append(i)
        kept_tags = sorted({i["version"] for i in tagged if i["digest"] in keep_digests})
        print(f"{repo}: {len({i['id'] for i in imgs})} images, deleting {len(doomed)}, keeping tags {kept_tags}")
        to_delete += doomed

    if not a.apply:
        print(f"\ndry-run: {len(to_delete)} images would be deleted; re-run with --apply")
        return
    for i in to_delete:
        print("delete", i["repository-name"], i.get("version") or i["digest"][:19])
        sh("oci", "artifacts", "container", "image", "delete", "--image-id", i["id"], "--force")
    print(f"deleted {len(to_delete)} images")


if __name__ == "__main__":
    main()
