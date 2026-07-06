import aiohttp


class RequestModule:
    
    def __init__(self, *args, **settings):
        self.kwargs = settings
    
    async def init(self):                
        self.session = aiohttp.ClientSession(**self.kwargs)
        
    
timeout = aiohttp.ClientTimeout(total=10)
request = RequestModule()