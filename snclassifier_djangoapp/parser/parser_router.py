from .youtube_parser import get_video_comments
from .vk_parser import get_vk_comments
from .google_maps_parser import get_google_maps_reviews

def get_comments(link):
    if 'youtube.com' in link or 'youtu.be' in link:
        comments = get_video_comments(link)
    if 'vk.com' in link:
        comments = get_vk_comments(link)
    if 'google.com/maps' in link or 'maps.app.goo.gl' in link:
        comments = get_google_maps_reviews(link)
    return comments