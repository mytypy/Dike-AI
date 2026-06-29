import aiohttp


class RequestModule:
    
    def __init__(self, *args, **settings):
        self.kwargs = settings
    
    async def init(self):                
        self.session = aiohttp.ClientSession()
        
    
timeout = aiohttp.ClientTimeout(total=10)
request = RequestModule(trust_env=True, timeout=timeout)