from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

app = FastAPI(title="MegaMart ERP Internal API")

ALLOWED_ORIGINS = [
    "https://internal.megamart.com"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,         
    allow_credentials=True,
    allow_methods=["GET", "POST"],       
    allow_headers=["Content-Type", "X-User-Role"], 
)

RBAC_RULES = {
    "/api/v1/system/settings": ["ADMIN"],
    "/api/v1/salary/modify": ["ADMIN", "HR"],
    "/api/v1/profile": ["ADMIN", "HR", "STAFF"]
}

class RoleBasedAccessControlMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method == "OPTIONS":
            return await call_next(request)
            
        path = request.url.path
        if path.startswith("/docs") or path.startswith("/openapi"):
            return await call_next(request)

        if path in RBAC_RULES:
            user_role = request.headers.get("X-User-Role")
            allowed_roles = RBAC_RULES[path]

            if not user_role or user_role not in allowed_roles:
                return JSONResponse(
                    status_code=403,
                    content={"error": "Permission Denied"}
                )

        response = await call_next(request)
        return response

app.add_middleware(RoleBasedAccessControlMiddleware)

@app.get("/api/v1/system/settings")
async def get_system_settings():
    return {"message": "Welcome ADMIN. System settings loaded."}

@app.get("/api/v1/salary/modify")
async def modify_salary():
    return {"message": "Salary modification portal accessed."}

@app.get("/api/v1/profile")
async def get_profile():
    return {"message": "User profile information loaded."}