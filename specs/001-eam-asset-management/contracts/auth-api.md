# Contract: Authentication API

**Base path**: `/api/v1/auth`
**Auth**: None required for login; JWT Bearer for all other endpoints.

---

## POST /auth/login

Authenticate user and return access token.

**Request**:
```json
{ "email": "user@plant.com", "password": "string" }
```

**Response 200**:
```json
{
  "access_token": "eyJ...",
  "token_type": "bearer",
  "expires_in": 3600,
  "user": {
    "id": "uuid",
    "email": "user@plant.com",
    "full_name": "string",
    "role": "administrator | technician | auditor",
    "plant_id": "uuid | null"
  }
}
```

**Response 401**: Invalid credentials.

---

## POST /auth/logout

Invalidate current token (server-side token revocation via Redis denylist).

**Response 204**: No content.

---

## GET /auth/me

Return current authenticated user profile.

**Response 200**: Same `user` object as login response.
