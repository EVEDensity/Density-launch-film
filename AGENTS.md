# Working on a Density Launch Film

For a film request, start with the [Density Launch Film skill](plugin/skills/density-launch-film/SKILL.md) and use the repository root for the production commands. [Production guide](DIRECTOR.md)

Keep each storyboard, selected JPEGs and source credits under `films/<slug>/`. Put working candidates in `candidate-media/` and exports, previews and review frames in `renders/` under the same film. Both directories are ignored by Git.

Edit the root tools, style guides and runtime documentation first, then sync the standalone skill with `python tools/package_skill.py`. [Packaging and tests](docs/toolkit.md#维护与发布)
