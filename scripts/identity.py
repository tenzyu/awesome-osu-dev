"""Published-package identities and evidence-backed repository associations.

The resource URL or a complete set of typed observations owns the published
package coordinate. Repository membership is a relation, never a package key.
There is no independently maintained identity index.
"""
from dataclasses import dataclass
import re
from urllib.parse import urlsplit, unquote

NAME = re.compile(r'[A-Za-z0-9_-]+')
PATH = re.compile(r'[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+')
SHA = re.compile(r'[a-f0-9]{40}')
PYPI_NAME = re.compile(r'[A-Za-z0-9](?:[A-Za-z0-9._-]*[A-Za-z0-9])?')
REGISTRY_KIND = {'cargo-registry': 'cargo', 'pypi-registry': 'pypi', 'npm-registry': 'npm'}
MANIFEST_KIND = {'cargo-manifest': 'cargo', 'pypi-manifest': 'pypi', 'npm-manifest': 'npm'}
MANIFEST_FILES = {'cargo': {'Cargo.toml'}, 'pypi': {'pyproject.toml', 'setup.py', 'setup.cfg'}, 'npm': {'package.json'}}



def valid_path(value):
    return isinstance(value, str) and PATH.fullmatch(value) and all(
        part not in {'.', '..'} for part in value.split('/'))


def repo_path(value):
    if not valid_path(value):
        raise ValueError('invalid identity repository path')
    return value.casefold()


def cargo_key(name):
    if not isinstance(name, str) or not NAME.fullmatch(name):
        raise ValueError('invalid Cargo package coordinate')
    return ('cargo', name.casefold())


def pypi_key(name):
    if not isinstance(name, str) or not PYPI_NAME.fullmatch(name):
        raise ValueError('invalid PyPI package coordinate')
    return ('pypi', re.sub(r'[-_.]+', '-', name).lower())


NPM_NAME = re.compile(r'(?:@[a-z0-9][a-z0-9._-]*/)?[a-z0-9][a-z0-9._-]*')


def npm_key(name):
    if not isinstance(name, str) or not NPM_NAME.fullmatch(name):
        raise ValueError('invalid npm package coordinate')
    return ('npm', name)


def coordinate(ecosystem, name):
    return {'cargo': cargo_key, 'pypi': pypi_key, 'npm': npm_key}[ecosystem](name)


def url_parts(url):
    p = urlsplit(url)
    if p.scheme != 'https' or p.username or p.password or p.port not in (None, 443):
        raise ValueError('identity requires a public HTTPS URL')
    return p.hostname, p.path.strip('/').split('/')


def package_url_key(url):
    """Recognize published package landing pages, not arbitrary component URLs."""
    host, parts = url_parts(url)
    if urlsplit(url).fragment:
        return None
    if host == 'pypi.org' and parts[0] == 'project' and (
            len(parts) == 2 or len(parts) == 3 and re.match(r'[0-9]', parts[2])):
        return pypi_key(parts[1]) if PYPI_NAME.fullmatch(parts[1]) else None
    if host in ('www.npmjs.com', 'npmjs.com') and parts[0] == 'package':
        # Exact landing pages and version pages, including scoped packages.
        n = 2 if len(parts) > 1 and parts[1].startswith('@') else 1
        name = '/'.join(parts[1:1+n])
        tail = parts[1+n:]
        if (not tail or len(tail) == 2 and tail[0] == 'v') and NPM_NAME.fullmatch(name):
            return npm_key(name)
        return None
    name = None
    if host == 'crates.io' and len(parts) in (2, 3) and parts[0] == 'crates':
        name = parts[1]
    elif host == 'docs.rs':
        if parts[0] == 'crate':
            if len(parts) in (2, 3) or len(parts) == 4 and parts[3] in {'builds', 'features'}:
                name = parts[1]
        elif len(parts) in (2, 3) and (parts[1] == 'latest' or
                                       re.fullmatch(r'[0-9]+[.][0-9A-Za-z.+-]+', parts[1])) and (
                len(parts) == 2 or parts[2] == parts[0].replace('-', '_')):
            name = parts[0]
    return cargo_key(name) if name and NAME.fullmatch(name) else None


def observation(e):
    """Check the provenance *shape* of a typed observation, not its entailment."""
    f = e.get('identity')
    if 'identity' not in e:
        return None
    if not isinstance(f, dict):
        raise ValueError('invalid identity observation')
    if e.get('access') != 'retrieved' or not e.get('locator'):
        raise ValueError('identity observation must be retrieved and located')
    kind = f['kind']
    host, parts = url_parts(e['url'])
    if kind in REGISTRY_KIND:
        ecosystem = REGISTRY_KIND[kind]
        key = coordinate(ecosystem, f['name'])
        repo_path(f['repository'])
        if ecosystem == 'cargo':
            matches = host == 'crates.io' and parts == ['api', 'v1', 'crates', f['name']]
        elif ecosystem == 'pypi':
            matches = (host == 'pypi.org' and len(parts) == 4 and parts[0] == 'pypi'
                       and parts[3] == 'json' and parts[2] == f['version']
                       and coordinate(ecosystem, parts[1]) == key)
        else:
            matches = (host == 'registry.npmjs.org' and len(parts) >= 2
                       and parts[-1] == f['version']
                       and unquote('/'.join(parts[:-1])) == key[1])
        if e['source_type'] != 'package-registry' or not matches:
            raise ValueError('Package registry observation URL does not identify its package')
    elif kind in MANIFEST_KIND:
        ecosystem = MANIFEST_KIND[kind]
        coordinate(ecosystem, f['name']); repo_path(f['repository'])
        if (e['source_type'] != 'primary-document' or host != 'github.com' or
                len(parts) < 5 or parts[2] != 'blob' or not SHA.fullmatch(parts[3]) or
                parts[-1] not in MANIFEST_FILES[ecosystem] or not SHA.fullmatch(e.get('blob_sha') or '')):
            raise ValueError('Package manifest observation requires a pinned Git blob')
        repo_path('/'.join(parts[:2]))
    elif kind == 'github-repository':
        requested = repo_path(f['requested']); repo_path(f['path'])
        if (e['source_type'] != 'repository-metadata' or host != 'api.github.com' or
                len(parts) != 3 or parts[0] != 'repos' or
                repo_path('/'.join(parts[1:])) != requested or
                not re.fullmatch(r'[1-9][0-9]*', f['provider_id'])):
            raise ValueError('GitHub identity observation does not resolve its requested path')
    else:
        raise ValueError('unknown identity observation')
    return f


@dataclass(frozen=True)
class Binding:
    key: tuple[str, str]
    provider_id: str
    paths: frozenset[str]
    resolutions: tuple[tuple[str, str], ...]
    manifest_revisions: frozenset[str]


def package_binding(evidence):
    """Build a proof from registry, pinned manifest and provider observations.

    A manifest name or a fork's copied README alone cannot claim the namespace
    of a published package. The registry-declared and manifest-declared
    repository paths must have been resolved to the same provider identity.
    """
    facts = [(e, observation(e)) for e in evidence if 'identity' in e]
    if not facts:
        return None
    registry = [f for _, f in facts if f['kind'] in REGISTRY_KIND]
    manifests = [(e, f) for e, f in facts if f['kind'] in MANIFEST_KIND]
    resolutions = [f for _, f in facts if f['kind'] == 'github-repository']
    if not registry or not manifests or not resolutions:
        raise ValueError('incomplete package identity evidence')
    keys = ({coordinate(REGISTRY_KIND[f['kind']], f['name']) for f in registry} |
            {coordinate(MANIFEST_KIND[f['kind']], f['name']) for _, f in manifests})
    providers = {f['provider_id'] for f in resolutions}
    if len(keys) != 1 or len(providers) != 1:
        raise ValueError('conflicting package identity evidence')
    requested = {repo_path(f['requested']) for f in resolutions}
    paths = requested | {repo_path(f['path']) for f in resolutions}
    if not {repo_path(f['repository']) for f in registry + [f for _, f in manifests]} <= requested:
        raise ValueError('unresolved package-declared repository identity')
    manifest_revisions = set()
    for e, _ in manifests:
        _, parts = url_parts(e['url'])
        if repo_path('/'.join(parts[:2])) not in paths:
            raise ValueError('manifest belongs to a different repository identity')
        manifest_revisions.add(parts[3])
    return Binding(next(iter(keys)), next(iter(providers)), frozenset(paths),
                   tuple((f['requested'], f['path']) for f in resolutions),
                   frozenset(manifest_revisions))


def candidate_binding(evidence, candidate, prepared):
    binding = package_binding(evidence)
    if binding:
        if (binding.provider_id != candidate['provider_id'] or
                repo_path(candidate['name']) not in binding.paths or
                binding.manifest_revisions != {prepared['commit_sha']}):
            raise ValueError('package identity evidence does not bind prepared candidate revision')
        if len({repo_path(path) for _, path in binding.resolutions}) != 1:
            raise ValueError('conflicting current repository paths in admission')
    return binding


def resource_key(reg, resource):
    key = package_url_key(resource['url'])
    proof = package_binding(reg.resource_evidence(resource))
    repo = reg.repos.get(resource['repository_id'])
    if proof:
        if key and key != proof.key:
            raise ValueError('resource URL conflicts with published package identity')
        if (not repo or repo['provider_id'] != proof.provider_id or
                not proof.paths <= {repo_path(p) for p in [repo['path'], *repo['aliases']]}):
            raise ValueError('package association conflicts with canonical repository identity')
        return proof.key
    if key and resource['repository_id'] is not None:
        raise ValueError('published package repository association requires identity evidence')
    return key


def identity_errors(reg):
    errors = []
    owners = {}
    for eid, e in reg.evidence.items():
        try:
            observation(e)
        except (ValueError, TypeError, KeyError) as exc:
            errors.append(f'identity evidence {eid}: {exc}')
    for rid, resource in reg.resources.items():
        try:
            key = resource_key(reg, resource)
            if key and key in owners and owners[key] != rid:
                raise ValueError(f'duplicate published package identity {key}: {owners[key]}, {rid}')
            if key:
                owners[key] = rid
        except (ValueError, TypeError, KeyError) as exc:
            errors.append(f'resource identity {rid}: {exc}')
    return errors


def review_evidence(e):
    return (e.get('access') == 'retrieved' and
            e.get('source_type') not in ('directory', 'inherited-ledger') and
            (e.get('source_type') != 'repository-metadata' or
             e.get('identity', {}).get('kind') == 'github-repository'))


def pinned_primary(e):
    return (review_evidence(e) and e.get('source_type') != 'repository-metadata' and
            e.get('url') and e.get('blob_sha') and e.get('locator'))


def admission_evidence(e):
    return (review_evidence(e) and e.get('url') and e.get('locator') and
            (e.get('blob_sha') or (e.get('identity') and observation(e))))
