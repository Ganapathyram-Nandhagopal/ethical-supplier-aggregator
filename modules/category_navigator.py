from typing import List, Dict, Any

class CategoryNavigator:
    def __init__(self, pagination_config: Dict[str, Any]):
        self.pagination_config = pagination_config
        self.visited_urls = set()
    
    def get_urls(self, seed_url: str, max_pages: int) -> List[str]:
        # Simple parameter based pagination for now
        # Currently supporting Strategy A -> URL_PARAM
        # More robust implementation can be added in iterations
        
        # We will parse this based on the spec
        urls = []
        param_name = self.pagination_config.get('param_name', 'page')
        start = self.pagination_config.get('start', 1)
        step = self.pagination_config.get('step', 1)
        
        for i in range(max_pages):
            page_num = start + (i * step)
            separator = "&" if "?" in seed_url else "?"
            url = f"{seed_url}{separator}{param_name}={page_num}"
            if url not in self.visited_urls:
                urls.append(url)
                self.visited_urls.add(url)
        return urls
