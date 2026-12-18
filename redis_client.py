import asyncio

class MockRedis:
    def __init__(self):
        self.store = {}
        
    async def get(self, key):
        return self.store.get(key)
        
    async def set(self, key, value, **kwargs):
        self.store[key] = value

    async def keys(self, pattern):
        # Simplistic matching, ignore pattern for now and just return all keys
        return list(self.store.keys())

    async def delete(self, key):
        if key in self.store:
            del self.store[key]

_mock_redis = MockRedis()

def get_redis_client():
    return _mock_redis
