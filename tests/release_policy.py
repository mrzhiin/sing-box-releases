"""Offline checks for the actual workflow steps; run on Linux with Bash, jq, Node and PyYAML."""
import json
import os
import subprocess
import tempfile
from pathlib import Path

import yaml


def steps(workflow, job):
    path = Path(__file__).resolve().parents[1] / '.github/workflows' / f'{workflow}.yml'
    return {s['name']: s for s in yaml.safe_load(path.read_text())['jobs'][job]['steps']}


# Only a genuine 404, a draft or a prerelease may proceed to the write step.
guard = steps('publish', 'publish')['Protect published stable releases']['with']['script']
subprocess.run(['node', '-e', '''
const assert = require('node:assert/strict');
const check = async (getReleaseByTag) => {
  const github = {rest: {repos: {getReleaseByTag}}}, context = {repo: {}};
''' + guard + '''
};
(async () => {
  const fail = status => () => { throw Object.assign(Error(), {status}); };
  await check(fail(404));
  for (const status of [403, 500]) await assert.rejects(check(fail(status)), {status});
  for (const [draft, prerelease] of [[true, false], [false, true]]) {
    await check(() => ({data: {draft, prerelease}}));
  }
  await assert.rejects(check(() => ({data: {draft: false, prerelease: false}})), /stable release/);
})().catch(err => { console.error(err); process.exitCode = 1; });
'''], check=True)

meta = steps('docker', 'docker')['Download and validate release manifest']
mock_gh = '''gh() {
  case "$1" in
    api) printf '%s\\n' "$RESPONSE";;
    release) return 0;;
    attestation) return "$VERIFY_EXIT";;
    *) return 2;;
  esac
}
'''
with tempfile.TemporaryDirectory() as tmp:
    root = Path(tmp)
    (root / 'metadata').mkdir()
    (root / 'metadata/build-manifest.json').write_text(json.dumps(dict(
        schema_version=2, repository='test/repo', workflow='.github/workflows/build.yml',
        version='1.0', source_sha='a' * 40, artifacts=[])))
    for draft, pre, latest, verify, expected in [
        (False, False, True, 0, 'true'), (False, False, False, 0, 'false'),
        (True, False, False, 0, None), (False, True, False, 0, None),
        (False, False, True, 1, None),
    ]:
        response = {'data': {'repository': {'release': dict(isDraft=draft, isPrerelease=pre, isLatest=latest)}}}
        output = root / 'output'
        output.write_text('')
        run = subprocess.run(['bash', '-c', mock_gh + meta['run']], cwd=tmp, capture_output=True,
                             env=dict(os.environ, RESPONSE=json.dumps(response), VERIFY_EXIT=str(verify),
                                      GITHUB_OUTPUT=str(output), GITHUB_REPOSITORY='test/repo',
                                      DEFAULT_BRANCH='main', RELEASE_TAG='v1.0', RELEASE_QUERY=meta['env']['RELEASE_QUERY']))
        assert (run.returncode == 0) == (expected is not None), (response, run.stderr)
        if expected is None:
            assert not output.read_text()
        else:
            assert f'is_latest={expected}' in output.read_text().splitlines()
print('release policy: OK')
