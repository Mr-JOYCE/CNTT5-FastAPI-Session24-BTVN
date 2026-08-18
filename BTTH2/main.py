from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from starlette.middleware.base import BaseHTTPMiddleware

app = FastAPI(title="FlashMove Logistics API")

ALLOWED_ORIGINS = [
    "https://driver.flashmove.io",
    "https://hub.flashmove.io"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH"],        
    allow_headers=["Content-Type", "X-Role-Identity"], 
)

RBAC_RULES = {
    "/api/v1/orders/assign": ["DISPATCHER"],
    "/api/v1/orders/status": ["DISPATCHER", "DRIVER"],
    "/api/v1/orders/track":  ["DISPATCHER", "DRIVER", "CUSTOMER_SUPPORT"]
}

class RoleBasedAccessControlMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        if request.method == "OPTIONS":
            return await call_next(request)
            
        path = request.url.path
        
        if path.startswith("/docs") or path.startswith("/openapi"):
            return await call_next(request)

        if path in RBAC_RULES:
            user_role = request.headers.get("X-Role-Identity")
            allowed_roles = RBAC_RULES[path]

            if not user_role or user_role not in allowed_roles:
                return JSONResponse(
                    status_code=403,
                    content={
                        "status": "Rejected", 
                        "reason": "Unauthorized action for this role"
                    }
                )

        response = await call_next(request)
        return response

app.add_middleware(RoleBasedAccessControlMiddleware)

@app.post("/api/v1/orders/assign")
async def assign_order():
    return {"message": "Order assigned successfully by DISPATCHER."}

@app.patch("/api/v1/orders/status")
async def update_order_status():
    return {"message": "Order status updated successfully."}

@app.get("/api/v1/orders/track")
async def track_order():
    return {"message": "Order tracking details loaded."}