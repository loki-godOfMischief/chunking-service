# LlamaParse Setup Guide

## Issue: "Not authenticated" Error

If you see this error when processing PDFs, it means LlamaParse needs proper authentication.

## Solution: Get LlamaCloud API Key

### Step 1: Sign Up for LlamaCloud (Free)

1. Visit: https://cloud.llamaindex.ai/
2. Sign up for a free account
3. Verify your email

### Step 2: Get Your API Key

1. Log in to LlamaCloud dashboard
2. Go to API Keys section
3. Create a new API key
4. Copy the key

### Step 3: Add to .env File

Edit your `.env` file and add:

```bash
LLAMA_CLOUD_API_KEY=llx-your-actual-api-key-here
```

### Step 4: Restart/Rerun

```bash
python process_ncert_book.py
```

## Alternative: Using OpenAI Key

LlamaParse may accept OpenAI keys in some cases. Make sure your `.env` has:

```bash
OPENAI_API_KEY=sk-your-openai-key-here
```

The script will try to use `LLAMA_CLOUD_API_KEY` first, then fall back to `OPENAI_API_KEY`.

## Verify Setup

Test your API key:

```bash
python -c "
from llama_parse import LlamaParse
from app.config import settings
parser = LlamaParse(api_key=settings.llama_cloud_api_key or settings.openai_api_key)
print('✅ LlamaParse initialized successfully')
"
```

## Troubleshooting

### Error: "Not authenticated"
- ✅ Check API key is in `.env` file
- ✅ Verify key starts with `llx-` (LlamaCloud) or `sk-` (OpenAI)
- ✅ Make sure no extra spaces in `.env` file
- ✅ Restart terminal/script after updating `.env`

### Error: "Rate limit exceeded"
- Free tier has limits
- Wait a few minutes and try again
- Consider upgrading plan for higher limits

### Error: "Invalid API key"
- Double-check key is correct
- Regenerate key in LlamaCloud dashboard
- Ensure no trailing spaces

## Free Tier Limits

LlamaCloud free tier typically includes:
- Limited API calls per month
- Basic PDF parsing
- Standard processing speed

For production use, consider upgrading.

## Need Help?

- LlamaCloud Docs: https://docs.llamaindex.ai/
- LlamaCloud Support: Check dashboard for support options
