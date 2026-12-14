import copy
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from identity import candidate_binding, identity_errors, package_binding, package_url_key, resource_key


class IdentityTest(unittest.TestCase):
    revision = 'a' * 40
    provider = '123'

    def facts(self, name='fixture-crate', requested='old/repo', current='new/repo', pid=None):
        pid = pid or self.provider
        def evidence(kind, source_type, url, locator, **fact):
            return {'identity': {'kind': kind, **fact}, 'source_type': source_type,
                    'url': url, 'locator': locator, 'access': 'retrieved',
                    'blob_sha': 'b' * 40 if kind == 'cargo-manifest' else None}
        return [evidence('cargo-registry', 'package-registry',
                         f'https://crates.io/api/v1/crates/{name}', 'crate.repository',
                         name=name, repository=requested),
                evidence('cargo-manifest', 'primary-document',
                         f'https://github.com/{current}/blob/{self.revision}/Cargo.toml',
                         'package', name=name, repository=requested, version='1.0.0'),
                evidence('github-repository', 'repository-metadata',
                         f'https://api.github.com/repos/{requested}', 'id, full_name',
                         requested=requested, path=current, provider_id=pid)]

    def resource(self, rid, url, ids=(), repo=None):
        return {'id': rid, 'url': url, 'evidence_ids': list(ids), 'repository_id': repo}

    def graph(self, resources, facts=(), repo=None):
        repo = repo or {'provider_id': self.provider, 'path': 'new/repo', 'aliases': ['old/repo']}
        reg = SimpleNamespace(repos={'repo': repo}, resources={r['id']: r for r in resources},
                              evidence={str(i): e for i, e in enumerate(facts)})
        reg.resource_evidence = lambda r: [reg.evidence[i] for i in r['evidence_ids']]
        return reg

    def test_package_coordinates_are_not_project_or_component_names(self):
        self.assertEqual(package_url_key('https://docs.rs/fixture-crate/latest/fixture_crate/'),
                         ('cargo', 'fixture-crate'))
        self.assertEqual(package_url_key('https://crates.io/crates/fixture-crate'),
                         ('cargo', 'fixture-crate'))
        for url in ('https://github.com/new/repo', 'https://docs.rs/about',
                    'https://docs.rs/fixture-crate/latest/fixture_crate/component/',
                    'https://docs.rs/fixture-crate/latest/other_component/',
                    'https://docs.rs/fixture-crate/latest/fixture_crate/#component'):
            self.assertIsNone(package_url_key(url))

    def pypi_facts(self, name='Example_Pkg'):
        facts = self.facts()
        facts[0].update(url='https://pypi.org/pypi/example-pkg/1.0/json',
                        identity={'kind':'pypi-registry','name':name,'version':'1.0',
                                  'repository':'old/repo'})
        facts[1].update(url=f'https://github.com/new/repo/blob/{self.revision}/pyproject.toml',
                        identity={'kind':'pypi-manifest','name':'example.pkg','version':None,
                                  'repository':'old/repo'})
        return facts

    def test_pypi_pep503_namespace_and_provenance(self):
        self.assertEqual(package_url_key('https://pypi.org/project/Example_Pkg/'),
                         ('pypi','example-pkg'))
        self.assertEqual(package_url_key('https://pypi.org/project/example.pkg/1.0/'),
                         ('pypi','example-pkg'))
        self.assertNotEqual(package_url_key('https://crates.io/crates/example-pkg'),
                            package_url_key('https://pypi.org/project/example-pkg/'))
        self.assertIsNone(package_url_key('https://pypi.org/project/example-pkg/history/'))
        facts = self.pypi_facts()
        proof = candidate_binding(facts, {'provider_id':self.provider,'name':'new/repo'},
                                  {'commit_sha':self.revision})
        self.assertEqual(proof.key,('pypi','example-pkg'))
        with self.assertRaisesRegex(ValueError,'does not bind'):
            candidate_binding(facts, {'provider_id':'456','name':'fork/repo'},
                              {'commit_sha':self.revision})
        wrong = copy.deepcopy(facts)
        wrong[0]['url'] = 'https://pypi.org/pypi/example-pkg/2.0/json'
        with self.assertRaisesRegex(ValueError,'URL does not identify'):
            package_binding(wrong)
        with self.assertRaisesRegex(ValueError,'conflicting'):
            package_binding([facts[0],self.facts('example-pkg')[1],facts[2]])

    def test_pypi_duplicate_aliases_rejected_but_cargo_namespace_is_distinct(self):
        a = self.resource('a','https://pypi.org/project/Example_Pkg/')
        b = self.resource('b','https://pypi.org/project/example.pkg/')
        self.assertIn('duplicate published package identity',' '.join(identity_errors(self.graph([a,b]))))
        b['url'] = 'https://crates.io/crates/example-pkg'
        self.assertEqual(identity_errors(self.graph([a,b])),[])

    def test_npm_scoped_identity_and_versioned_registry_url(self):
        key=('npm','@scope/example')
        self.assertEqual(package_url_key('https://www.npmjs.com/package/@scope/example'),key)
        self.assertEqual(package_url_key('https://www.npmjs.com/package/@scope/example/v/1.0.0'),key)
        self.assertIsNone(package_url_key('https://www.npmjs.com/package/@scope/example/access'))
        f=self.facts()
        f[0].update(url='https://registry.npmjs.org/@scope%2Fexample/1.0.0',
                    identity={'kind':'npm-registry','name':key[1],
                              'version':'1.0.0','repository':'old/repo'})
        f[1].update(url=f'https://github.com/new/repo/blob/{self.revision}/packages/example/package.json',
                    identity={'kind':'npm-manifest','name':key[1],
                              'version':'1.0.0','repository':'old/repo'})
        self.assertEqual(package_binding(f).key,key)
        with self.assertRaisesRegex(ValueError,'does not bind'):
            candidate_binding(f,{'provider_id':'999','name':'fork/repo'},{'commit_sha':self.revision})
        f[0]['url']='https://registry.npmjs.org/@other%2Fexample/1.0.0'
        with self.assertRaisesRegex(ValueError,'URL does not identify'):
            package_binding(f)

    def test_package_binding_requires_all_three_observations(self):
        evidence = self.facts()
        proof = candidate_binding(evidence, {'provider_id': self.provider, 'name': 'new/repo'},
                                  {'commit_sha': self.revision})
        self.assertEqual(proof.key, ('cargo', 'fixture-crate'))
        self.assertEqual(proof.paths, {'old/repo', 'new/repo'})
        for i in range(3):
            with self.assertRaisesRegex(ValueError, 'incomplete'):
                package_binding(evidence[:i] + evidence[i+1:])

    def test_fork_or_stale_revision_cannot_claim_published_package(self):
        for candidate, prepared in [({'provider_id': '456', 'name': 'fork/repo'}, self.revision),
                                    ({'provider_id': self.provider, 'name': 'new/repo'}, 'c'*40)]:
            with self.assertRaisesRegex(ValueError, 'does not bind'):
                candidate_binding(self.facts(), candidate, {'commit_sha': prepared})
        facts = self.facts()
        facts[1]['url'] = f'https://github.com/fork/repo/blob/{self.revision}/Cargo.toml'
        with self.assertRaisesRegex(ValueError, 'different repository'):
            package_binding(facts)

    def test_conflicting_package_or_provider_evidence_is_rejected(self):
        for extra in (self.facts('other')[0], self.facts(pid='456')[2]):
            with self.assertRaisesRegex(ValueError, 'conflicting'):
                package_binding(self.facts() + [extra])

    def test_rename_preserves_identity_and_allows_distinct_packages_per_repo(self):
        facts = self.facts() + self.facts('other-crate')
        a = self.resource('a', 'https://docs.rs/fixture-crate/latest/fixture_crate/', ['0','1','2'], 'repo')
        b = self.resource('b', 'https://crates.io/crates/other-crate', ['3','4','5'], 'repo')
        reg = self.graph([a,b], facts, {'provider_id': self.provider, 'path':'newer/repo',
                                        'aliases':['old/repo','new/repo']})
        self.assertEqual(identity_errors(reg), [])
        self.assertNotEqual(resource_key(reg,a), resource_key(reg,b))
        reg.repos['repo']['provider_id']='456'
        self.assertIn('conflicts with canonical repository identity', ' '.join(identity_errors(reg)))

    def test_duplicates_and_unproven_association_are_rejected(self):
        a = self.resource('a', 'https://docs.rs/fixture-crate/latest/fixture_crate/')
        b = self.resource('b', 'https://github.com/new/repo', ['0','1','2'], 'repo')
        self.assertIn('duplicate published package identity', ' '.join(identity_errors(self.graph([a,b],self.facts()))))
        b = self.resource('b', 'https://crates.io/crates/fixture-crate')
        self.assertIn('duplicate published package identity', ' '.join(identity_errors(self.graph([a,b]))))
        a['repository_id'] = 'repo'
        self.assertIn('requires identity evidence', ' '.join(identity_errors(self.graph([a]))))

    def test_same_name_or_repo_does_not_establish_package_identity(self):
        a = self.resource('a', 'https://github.com/new/repo/tree/main/component-a', repo='repo')
        b = self.resource('b', 'https://github.com/new/repo/tree/main/component-b', repo='repo')
        a['name'] = b['name'] = 'same'
        self.assertEqual(identity_errors(self.graph([a,b])), [])
        self.assertIsNone(resource_key(self.graph([a,b]),a))

    def test_registry_path_and_namespace_are_bound(self):
        facts = self.facts()
        facts[0]['url'] = 'https://crates.io/api/v1/crates/other-crate'
        with self.assertRaisesRegex(ValueError,'URL does not identify'):
            package_binding(facts)
        facts = self.facts()
        facts[0]['identity']['repository'] = 'different/repo'
        with self.assertRaisesRegex(ValueError,'unresolved package-declared'):
            package_binding(facts)


if __name__ == '__main__':
    unittest.main()
