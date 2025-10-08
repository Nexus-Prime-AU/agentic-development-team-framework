# Autonomous SDLC Framework

Autonomous Software Development Lifecycle framework powered by the **Claude Agent SDK**.

## Quick Start

```bash
# 1. Setup
cd "/Users/shanespeering/Dev/dev team 1a"
source .venv/bin/activate

# 2. Create your project with requirements
mkdir /path/to/my-project
mkdir /path/to/my-project/requirements
echo "Title: My App\n\nRequirements:\n1. Feature A\n2. Feature B" > /path/to/my-project/requirements/1.txt

# 3. Run the framework
python run_sdlc.py /path/to/my-project

# Done! Agents will autonomously build your project
```

## Usage

**Basic:**
```bash
python run_sdlc.py /path/to/project
```

**Specific issue:**
```bash
python run_sdlc.py /path/to/project --issue 1
```

**Without git:**
```bash
python run_sdlc.py /path/to/project --no-git
```

## How It Works

1. Drop requirements file in `project/requirements/1.txt`
2. Run framework
3. **Tanya** creates PRD
4. **Cowboy** creates engineering tasks
5. **Developer** implements ALL code autonomously
6. **Colin** reviews code
7. Done!

## What Makes This Different

- ✅ Agents make decisions (not templates)
- ✅ Uses Claude Agent SDK (not manual API calls)
- ✅ Agents iterate until success
- ✅ Self-correcting (builds must pass)
- ✅ Works on any directory
- ✅ Optional git

See documentation/NEW_ARCHITECTURE.md for full details.
