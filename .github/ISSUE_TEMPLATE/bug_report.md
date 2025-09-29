---
name: Bug Report
about: Create a report to help us improve
title: "[BUG] "
labels: "bug"
assignees: ""
---

**Describe the bug**
A clear and concise description of what the bug is.

**To Reproduce**
Steps to reproduce the behavior:

1. Run command '...' or call function '...'
2. With parameters '...'
3. See error

**Expected behavior**
A clear and concise description of what you expected to happen.

**Actual behavior**
What actually happened instead.

**Error message/logs**

```
Paste the full error message or relevant log output here
```

**Environment (please complete the following information):**

- OS: [e.g. Windows 10, Ubuntu 20.04, macOS 12.0]
- Python version: [e.g. 3.9.7]
- TTS Generator version: [e.g. 1.0.0]
- PyTorch version: [e.g. 1.12.0]
- CUDA version (if applicable): [e.g. 11.3]

**Dependencies**
Output of `pip list` or `conda list`:

```
Paste output here
```

**Code sample**
Minimal code example that reproduces the issue:

```python
from tts import TTSGenerator

# Your code here
tts = TTSGenerator()
result = tts.speak("test")  # This fails
```

**Audio file (if applicable)**
If the issue is related to audio output, please attach the generated audio file or describe the audio quality issue.

**Additional context**
Add any other context about the problem here.

**Possible solution**
If you have any ideas about what might be causing the issue or how to fix it, please share them here.
