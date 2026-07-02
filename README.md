# SHL AI Assessment Recommender

A FastAPI-based conversational recommender that helps hiring teams find relevant SHL assessments from the SHL Individual Test Solutions catalog.

## Features

- Clarifies vague assessment requests
- Recommends SHL assessments based on role and skills
- Supports refinements using full conversation history
- Compares two SHL assessments
- Refuses off-topic requests
- Returns only URLs stored in the SHL catalog data
- Stateless API design

## API Endpoints

### Health Check

`GET /health`

Response:

```json
{
  "status": "ok"
}