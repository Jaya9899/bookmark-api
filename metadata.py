import httpx 
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse
from keybert import KeyBERT

kb_model=KeyBERT()

def extract_tags(text: str,max_tags:int=10)->list[str]:
    if not text or len(text.strip())<20:
        return []
    keywords=kb_model.extract_keywords(
        text,
        keyphrase_ngram_range=(1,2),
        stop_words="english",
        top_n=max_tags,
        diversity=0.7
    )
    
    return [k[0] for k in keywords]


async def fetch_metadata(url:str)->dict:
    #without this header our req looks like a bot/browser
    headers={
        "User-Agent":"Mozfilla/5.0 (compatible; BookmarkBot/1.0)"
    }
    try:
        #creating a client to send requests to the url and get the response
        #timeout->wait max 10 secs
        #follow_redirects=True->if the url redirects to another url we follow it and get the final response
        async with httpx.AsyncClient(timeout=10,follow_redirects=True) as client:
            response=await client.get(url,headers=headers)
    except Exception:
        return {"title":None,"description":None,"favicon":None}
    #bs4 converts into a tree structure
    soup=BeautifulSoup(response.text,"html.parser")
    title=(
        soup.find("meta",property="og:title") and 
        soup.find("meta",property="og:title").get("content")
                  
    ) or(
        soup.find("title") and soup.find("title").text.strip()
        
    )
    description=(
        soup.find("meta",property="og:description") and 
        soup.find("meta",property="og:description").get("content")
    ) or(   
        soup.find("meta",attrs={"name":"description"}) and
        soup.find("meta",attrs={"name":"description"}).get("content")
    )
    
    favicon_tag=soup.find("link",rel=lambda r: r and "icon" in r)
    if favicon_tag and favicon_tag.get("href"):
        favicon=urljoin(url,favicon_tag["href"])
    else:
        parsed=urlparse(url)
        favicon=f"{parsed.scheme}://{parsed.netloc}/favicon.ico"
    for tag in soup(["script","style","nav","footer","header","aside"]):
        tag.decompose()
    body=soup.get_text(separator=" ", strip=True)
    body=" ".join(body.split())[:3000]
    return{
        "title":title,
        "description":description,
        "favicon":favicon,
        "body_text":body
    }