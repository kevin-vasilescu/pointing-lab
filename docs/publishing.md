# Publishing to PyPI

1. Tag a release: `git tag -a v0.1.0 -m "v0.1.0" && git push origin v0.1.0`.
2. The release workflow builds sdist and wheel and attaches them to the GitHub Release.
3. To publish to PyPI later, use trusted publishing (no token needed):
4. Add a `pypi-publish` job to the release workflow with `permissions: id-token: write`.
5. Use `pypa/gh-action-pypi-publish@release/v1`.
6. Configure the trusted publisher on PyPI for this repo and workflow.
7. Run `twine check dist/*` before publishing.
8. Do not store PyPI tokens in the repo.
9. Verify the upload with `pip install pointing-lab` from a clean environment.
10. Bump the version in `pyproject.toml` and `CHANGELOG.md` for each release.
