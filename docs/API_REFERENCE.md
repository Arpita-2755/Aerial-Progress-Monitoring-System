# API Reference

Base URL: `http://localhost:5000`

Authentication:

- `POST /api/auth/register`
- `POST /api/auth/login`
- `GET /api/auth/me`
- `POST /api/auth/logout`

Projects:

- `GET /api/projects`
- `POST /api/projects`
- `GET /api/projects/<id>`
- `DELETE /api/projects/<id>`
- `POST /api/projects/<id>/upload`
- `POST /api/projects/<id>/compare`
- `GET /api/projects/<id>/analytics`
- `GET /api/projects/<id>/comparisons`

Reports:

- `POST /api/reports/project/<id>`

Admin:

- `GET /api/admin/users`
- `GET /api/admin/projects`
- `GET /api/admin/uploads`
- `DELETE /api/admin/projects/<id>`
