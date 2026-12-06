# Event Reminder Application – API Documentation

These API routes are implemented in `app.py`. They return JSON.

## 1. View all events
- Method: `GET`
- URL: `/api/events`
- Purpose: Returns all saved events ordered by date and time.

## 2. Create an event
- Method: `POST`
- URL: `/api/events`
- Header: `Content-Type: application/json`
- Example request body:
```json
{
  "title": "Project Review",
  "description": "Review project progress",
  "event_date": "2026-12-20",
  "event_time": "10:00",
  "reminder_minutes": 15
}
```
- Success: HTTP 201 with the new event ID.
- Invalid or missing required fields: HTTP 400.

## 3. Delete an event
- Method: `DELETE`
- URL: `/api/events/1`
- Replace `1` with the event ID.
- Success: HTTP 200.
- Unknown ID: HTTP 404.

## Important limitation
The reminder lead-time value is stored with the event. This starter project does not yet run a background scheduler or send email/SMS/push notifications. Do not describe those notifications as implemented unless your team adds and tests that feature.
