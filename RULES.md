# AutoGen Framework Project Rules

## Environment Setup

### API Key Loading
Python doesn't automatically load `.env` files. Always add this pattern to scripts using AutoGen:

```python
from dotenv import load_dotenv
load_dotenv()  # Must be called before creating model clients
```

### Required Files
- `.env` in project root with `OPENAI_API_KEY=your_key_here`
- `python-dotenv` in `requirements.txt`

## Development Process

### Stage Completion Requirements
- [ ] Code runs without errors
- [ ] Dependencies added to `requirements.txt` 
- [ ] `IMPLEMENTATION_PLAN.md` status updated
- [ ] Working code committed

### Testing
- Test incrementally after each change
- Verify imports with `python test_setup.py` before API calls