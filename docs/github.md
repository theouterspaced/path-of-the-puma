# First push to GitHub

Unzip the package. The inner `qosqo/` directory is the repository root. Open a terminal **inside** that directory. You should see `README.md`, `dev.py`, `game/` and the hidden `.gitignore` and `.gitattributes` files. The ZIP carries no Git history or credentials.

Create an empty repository on GitHub. Skip GitHub's initial README, licence and ignore file. Choose its visibility deliberately. A private repository keeps the source within the group you invite. See [credits and terms](credits.md) before making it public.

## Inspect and commit

```sh
python3.12 dev.py verify
python3.12 -m unittest discover -s checks -p 'test_*.py'
git init -b main
git add --all
git status --short
git diff --cached --stat
```

The first commit has many small files, including 1,320 calendar frames. Regular Git can store all of them. The largest file is a terrain tile under 19 MB. The upload form in a browser is awkward for this many files and may skip hidden files. Use Git on the extracted folder or add it to GitHub Desktop.

If the unzip utility lost executable mode bits, restore the script modes in the index after staging.

```sh
git update-index --chmod=+x dev.py packaging/build.sh packaging/qosqo packaging/qosqo-check tools/worldbuild.py studio/render.py
```

Check that the generated world, build output and secrets are absent from the staged files. This command should print nothing.

```sh
git ls-files -- 'game/data/**' 'game/.godot/**' 'build/**' '.venv/**' '*.flatpak' '*.pck' '*.zip' '.env'
```

Set the placeholder owner and repository name below to your actual GitHub destination. Git will use your normal authentication. Never put a token in the URL.

```sh
git commit -m "import qosqo 1.1.0 and the source build tools"
git remote add origin https://github.com/OWNER/REPOSITORY.git
git push -u origin main
```

For an existing project, create a branch in a fresh clone and copy the extracted contents into it, including dotfiles. Review the diff and reconcile any existing notices and history. You do not need a force push.

## After the first push

1. Open the repository home page and check that the picture, project link and documentation links work.
2. Clone into an empty directory and repeat the [build and tests](build.md). `git status --short` should be empty after a normal build with the reference editor.
3. Put installers, the optional ready-made source archive, guide and videos in release storage if you choose to distribute them. Keep `build/`, `game/data/`, editor caches, archives and binaries out of Git. The downloadable source ZIP that GitHub creates from a commit is the editable checkout and follows the same build steps as this repository.
4. Use [release.md](release.md) for packaging. The source repository has no dependency on a live release host, separate website or Git LFS account.

## Share a new snapshot

After committing, you can package exactly the tracked content of a revision from its root with Git. Use a new output name for each snapshot you want to keep.

```sh
mkdir -p build
git archive --format=zip --prefix=qosqo/ --output=build/qosqo-source.zip HEAD
sha256sum build/qosqo-source.zip
```

Only committed files are included. Unzip in a new directory and follow the build guide there before publishing. GitHub also picks up the supplied templates for game problems, place corrections and pull requests from `.github/`.
