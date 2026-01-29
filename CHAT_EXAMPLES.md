# Chat API Examples - NCERT History Book

This document provides practical curl examples for chatting with the vector embeddings from the NCERT Class 10 History book.

## Prerequisites

1. **Start the FastAPI server**:
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

2. **Get your book ID and topics**:
   ```bash
   # List all books
   curl "http://localhost:8000/books/"
   
   # Get topics for book ID 1
   curl "http://localhost:8000/books/1/topics"
   ```

## Chat Endpoint

**Endpoint**: `POST /chat/`

**Request Format**:
```json
{
  "book_id": 1,
  "topic_name": "Exact Topic Name from Database",
  "query": "Your question here"
}
```

**Response Format**:
```json
{
  "response": "AI-generated answer based on book content",
  "sources": [
    {
      "text": "Source text snippet...",
      "score": 0.89,
      "metadata": {
        "book_id": "1",
        "topic_name": "The Rise of Nationalism in Europe",
        "page_number": 15
      }
    }
  ]
}
```

---

## Example Queries

### Topic: The Rise of Nationalism in Europe

#### Question 1: Main Causes
```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Rise of Nationalism in Europe",
    "query": "What were the main causes of the rise of nationalism in Europe during the 19th century?"
  }'
```

#### Question 2: French Revolution Impact
```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Rise of Nationalism in Europe",
    "query": "Explain the significance of the French Revolution in spreading nationalist ideas across Europe."
  }'
```

#### Question 3: Unification Movements
```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Rise of Nationalism in Europe",
    "query": "How did the unification of Germany and Italy contribute to the spread of nationalism?"
  }'
```

---

### Topic: Nationalism in India

#### Question 4: Gandhi's Role
```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "Nationalism in India",
    "query": "What was the role of Mahatma Gandhi in the Indian independence movement?"
  }'
```

#### Question 5: Non-Cooperation Movement
```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "Nationalism in India",
    "query": "What happened during the Non-Cooperation Movement of 1920-1922? What were its main objectives?"
  }'
```

#### Question 6: Partition
```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "Nationalism in India",
    "query": "What were the causes and consequences of the partition of India in 1947?"
  }'
```

---

### Topic: The Making of a Global World

#### Question 7: World War Impact
```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Making of a Global World",
    "query": "How did the First World War impact the global economy and trade?"
  }'
```

#### Question 8: Colonialism
```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Making of a Global World",
    "query": "Explain how colonialism shaped the global economy in the 19th and 20th centuries."
  }'
```

---

### Topic: The Age of Industrialisation

#### Question 9: Industrial Revolution Comparison
```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Age of Industrialisation",
    "query": "What were the differences between the industrial revolution in Britain and other European countries?"
  }'
```

#### Question 10: Social Impact
```bash
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Age of Industrialisation",
    "query": "What were the social and economic impacts of industrialization on workers and society?"
  }'
```

---

## Using with Different Tools

### Using Python `requests`

```python
import requests

url = "http://localhost:8000/chat/"
payload = {
    "book_id": 1,
    "topic_name": "The Rise of Nationalism in Europe",
    "query": "What were the main causes of nationalism in Europe?"
}

response = requests.post(url, json=payload)
print(response.json())
```

### Using JavaScript `fetch`

```javascript
fetch('http://localhost:8000/chat/', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    book_id: 1,
    topic_name: "The Rise of Nationalism in Europe",
    query: "What were the main causes of nationalism in Europe?"
  })
})
.then(response => response.json())
.then(data => console.log(data));
```

### Using Postman

1. Method: `POST`
2. URL: `http://localhost:8000/chat/`
3. Headers: `Content-Type: application/json`
4. Body (raw JSON):
```json
{
  "book_id": 1,
  "topic_name": "The Rise of Nationalism in Europe",
  "query": "What were the main causes of nationalism in Europe?"
}
```

---

## Important Notes

### ✅ What Works

- Questions about **specific events** mentioned in the book
- Questions about **historical figures** discussed in the topic
- Questions about **causes and consequences** of events
- **Comparison questions** between different concepts
- Questions about **dates and timelines** (if mentioned in book)

### ⚠️ Limitations

- Answers come **ONLY** from the specified topic/chapter
- If information isn't in the book, AI will say so
- Topic name must match **exactly** as stored in database
- Book must be processed and stored in vector database first

### 🔍 How It Works

1. **Vector Search**: Finds similar chunks using cosine similarity
2. **Metadata Filtering**: Only searches within specified `book_id` and `topic_name`
3. **AutoMerging**: Combines child chunks with parent chunks for context
4. **LLM Generation**: GPT-4o generates answer from retrieved context
5. **Source Citation**: Returns source chunks with metadata

### 📊 Response Quality

- **High Similarity** (>0.8): Very relevant chunks found
- **Medium Similarity** (0.7-0.8): Relevant chunks found
- **Low Similarity** (<0.7): May not find relevant content (filtered out)

---

## Troubleshooting

### Error: Topic not found

**Problem**: `Topic 'X' not found for book 1`

**Solution**: Check exact topic name:
```bash
curl "http://localhost:8000/books/1/topics"
```

### Error: Book not found

**Problem**: `Book with id 1 not found`

**Solution**: List books and use correct ID:
```bash
curl "http://localhost:8000/books/"
```

### Empty Response

**Problem**: Response is empty or says "cannot answer"

**Solution**: 
- Question might be outside the topic scope
- Try rephrasing the question
- Check if book was processed successfully
- Verify vector embeddings were stored

---

## Best Practices

1. **Be Specific**: Ask specific questions about events/concepts in the book
2. **Use Topic Names**: Always use exact topic names from `/books/{id}/topics`
3. **Check Sources**: Review `sources` array to see where answer came from
4. **Rephrase**: If no answer, try rephrasing or asking more specific questions
5. **Topic Scope**: Stay within the topic - questions about other topics won't work

---

## Example Complete Workflow

```bash
# Step 1: Check if server is running
curl "http://localhost:8000/health"

# Step 2: List books
curl "http://localhost:8000/books/"

# Step 3: Get topics for book ID 1
curl "http://localhost:8000/books/1/topics"

# Step 4: Ask a question
curl -X POST "http://localhost:8000/chat/" \
  -H "Content-Type: application/json" \
  -d '{
    "book_id": 1,
    "topic_name": "The Rise of Nationalism in Europe",
    "query": "What were the main causes of nationalism in Europe?"
  }'
```

---

## Advanced: Using Similarity Parameters

The chat endpoint uses default similarity settings:
- `similarity_top_k`: 5 (retrieves top 5 chunks)
- `similarity_cutoff`: 0.7 (filters chunks below 0.7 similarity)

To modify these, you would need to update the code in `app/api/routes/chat.py`.
