# Working on a Density Launch Film

For a film request, start with the [Density Launch Film skill](plugin/skills/density-launch-film/SKILL.md) and use the repository root for the production commands. [Production guide](DIRECTOR.md)

Keep each storyboard, selected JPEGs or MP4 clips and source credits under `films/<slug>/`. Put working candidates in `candidate-media/` and exports, previews and review frames in `renders/` under the same film. Both directories are ignored by Git.

Edit the root tools, style guides and runtime documentation first, then refresh the project skill entries with `python tools/package_skill.py`. Release ZIPs bundle the runtime directly from the root files. [Packaging and tests](docs/toolkit.md#维护与发布)
