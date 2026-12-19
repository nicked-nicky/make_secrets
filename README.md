# make-secrets

Tiny interactive CLI that asks which secrets your flow needs and writes each one
to `secrets/<name>.txt`.

```text
? Which secrets does your flow need? (space to toggle, enter to confirm)
 » [x] db_password.txt  (password)   Database password - Postgres / MySQL user password
   [ ] jwt_secret.txt   (hex)        JWT signing secret - HS256 signing key (64 hex chars)
   [ ] session_secret.txt (base64)   Session secret - Cookie signing key (32 random bytes, base64)
```

## Usage

```sh
uv run make-secrets              # writes to ./secrets
uv run make-secrets -d ./env     # custom output directory
uv run make-secrets --force      # overwrite files that already exist
uv run make-secrets --no-gitignore  # don't touch .gitignore
```

| Key | Action |
| --- | --- |
| `↑` / `↓` (or `j` / `k`) | move |
| `space` | toggle |
| `a` | toggle all |
| `enter` | confirm (at least one must be selected) |
| `ctrl+c` | cancel |

Existing files are kept unless `--force` is passed. The CLI needs a real
interactive terminal.

## Output

```text
secrets/
├── db_password.txt          # 32-char password (letters + digits)
├── jwt_secret.txt           # 64 hex chars
├── session_secret.txt       # 32 random bytes, base64
├── encryption_key.txt       # 32 random bytes, base64
├── api_key.txt              # URL-safe token
├── webhook_secret.txt       # 64 hex chars
├── smtp_password.txt        # 32-char password
└── oauth_client_secret.txt  # URL-safe token
```

Each file contains only the secret value: no key name, no quotes, no trailing
newline, so `Path("secrets/jwt_secret.txt").read_text()` returns the exact
value. Files are `chmod 600` on POSIX systems.

### `.gitignore`

After writing secrets, the CLI makes sure the output directory is ignored:

- creates `.gitignore` in the current directory with `secrets/`, or
- appends the entry (e.g. `env/` when using `-d ./env`) if it is missing,
- does nothing if it is already listed.

The entry is skipped if the output directory is outside the current directory,
or with `--no-gitignore`.

## Customizing

- **Catalog** (which secrets appear in the picker): `src/make_secrets/catalog.py`.
  Each entry has a file stem (`key`), `subject`, `kind`, and a one-line `hint`.
- **Secret kinds** (how values are generated): `src/make_secrets/generate.py`.
  Built-in kinds are `password`, `token`, `hex`, `base64`, and `uuid`; all use
  Python's `secrets` module.
- **`.gitignore` hook**: `src/make_secrets/gitignore.py`.
- The picker is [questionary](https://github.com/tmbo/questionary).

## Build as a one-shot executable

Build a standalone binary with PyInstaller (via `uv`, nothing is added to the
project):

```sh
uv run --with pyinstaller pyinstaller --onefile --name make-secrets --paths src src/make_secrets/__main__.py
```

This produces a single file: `dist/make-secrets` (`dist\make-secrets.exe` on
Windows). It bundles Python and all dependencies, so it runs on machines
without Python installed.

### Install to your system

**macOS / Linux**

```sh
install -m 755 dist/make-secrets ~/.local/bin/make-secrets
# make sure ~/.local/bin is on your PATH, e.g. in ~/.bashrc or ~/.zshrc:
# export PATH="$HOME/.local/bin:$PATH"
```

**Windows (PowerShell)**

```powershell
New-Item -ItemType Directory -Force "$env:USERPROFILE\bin" | Out-Null
Copy-Item dist\make-secrets.exe "$env:USERPROFILE\bin\"
[Environment]::SetEnvironmentVariable(
  "Path",
  "$env:USERPROFILE\bin;" + [Environment]::GetEnvironmentVariable("Path", "User"),
  "User"
)
```

Open a new terminal afterwards, then verify with `make-secrets --help`.
