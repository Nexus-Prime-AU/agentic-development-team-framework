# Integration Tests - Quick Start Guide

## TL;DR (Too Long; Didn't Read)

```bash
# Terminal 1: Start web server
cd "/Users/shanespeering/Dev/dev team 1a"
python -m src.web_server.app

# Terminal 2: Run tests (in a NEW terminal)
cd "/Users/shanespeering/Dev/dev team 1a/tests/integration"
npm install
npm test
```

That's it! ✅

---

## What You Get

After running tests:
- ✅ **37 tests executed** (all should pass)
- ✅ **38 screenshots captured** in `screenshots/` folder
- ✅ **~24 seconds** execution time
- ✅ **Visual proof** all features work

---

## View Results

```bash
# See test summary
cat TEST_RESULTS.md

# Open screenshots folder
open screenshots/
```

---

## Troubleshooting

### Server not running?
```bash
# Check if server is up
curl http://localhost:5000/api/health
# Should return: {"status":"healthy"}
```

### Node not installed?
```bash
# Check Node version
node --version
# Should be v18 or higher
```

### Want to see the browser?
```bash
# Run with browser visible
HEADLESS=false npm test
```

---

## Need More Help?

- 📖 **Full Guide**: See `INSTRUCTIONS.md`
- 📊 **Test Details**: See `README.md`
- 🎯 **Test Results**: See `TEST_RESULTS.md` (in issues folder)
- 📦 **Delivery Info**: See `DELIVERY_SUMMARY.md`

---

**Happy Testing!** 🚀

_Terry - Test Engineer_
