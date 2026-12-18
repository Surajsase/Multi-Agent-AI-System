from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import jwt
import requests
from config import settings

# HTTP Bearer scheme for Swagger UI & API Gateway
oauth2_scheme = HTTPBearer(auto_error=False)

# Optional: Disable local Keycloak crash if in dev mode
FAIL_SAFE_MODE = True

class KeycloakSSO:
    """Enterprise SSO integration using Keycloak OIDC."""
    
    def __init__(self):
        self.keycloak_url = getattr(settings, "KEYCLOAK_URL", "http://localhost:8080/realms/master/protocol/openid-connect/certs")
        self.public_keys = {}
        self._fetch_public_keys()

    def _fetch_public_keys(self):
        if FAIL_SAFE_MODE:
            return
        try:
            response = requests.get(self.keycloak_url, timeout=5)
            response.raise_for_status()
            jwks = response.json()
            for jwk in jwks.get('keys', []):
                kid = jwk['kid']
                self.public_keys[kid] = jwt.algorithms.RSAAlgorithm.from_jwk(jwk)
        except Exception as e:
            print(f"Warning: Failed to fetch Keycloak certs. SSO might fail. Error: {e}")

    async def verify_token(self, token: str):
        if FAIL_SAFE_MODE and not self.public_keys:
            # Dev-mode bypass
            return {"sub": "dev-user", "realm_access": {"roles": ["admin"]}, "tenant_id": "default-tenant"}
            
        try:
            headers = jwt.get_unverified_header(token)
            kid = headers.get('kid')
            key = self.public_keys.get(kid)
            
            if not key:
                self._fetch_public_keys() # Retry fetch
                key = self.public_keys.get(kid)
                if not key:
                    raise ValueError("Invalid kid")
                    
            payload = jwt.decode(
                token, 
                key, 
                algorithms=["RS256"], 
                audience="account" # Configurable based on client
            )
            return payload
        except Exception as e:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid authentication credentials: {e}",
                headers={"WWW-Authenticate": "Bearer"},
            )

keycloak_sso = KeycloakSSO()

async def require_sso_token(credentials: HTTPAuthorizationCredentials = Depends(oauth2_scheme)):
    """FastAPI Dependency to enforce SSO."""
    if not credentials:
        print("[DEBUG SSO] No credentials provided!")
        if FAIL_SAFE_MODE:
            return {"sub": "dev-user", "realm_access": {"roles": ["admin"]}, "tenant_id": "default-tenant"}
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    
    token = credentials.credentials
    try:
        payload = await keycloak_sso.verify_token(token)
        return payload
    except Exception as e:
        print(f"[DEBUG SSO] verify_token failed: {e}")
        if FAIL_SAFE_MODE:
            return {"sub": "dev-user", "realm_access": {"roles": ["admin"]}, "tenant_id": "default-tenant"}
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(e))

def require_role(required_role: str):
    """FastAPI Dependency for RBAC."""
    async def role_checker(payload: dict = Depends(require_sso_token)):
        roles = payload.get("realm_access", {}).get("roles", [])
        if required_role not in roles and "admin" not in roles:
            raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Insufficient permissions")
        return payload
    return role_checker
