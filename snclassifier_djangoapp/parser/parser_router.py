from .youtube_parser import get_video_comments
from .vk_parser import get_vk_comments

def get_comments(link):
    if 'youtube.com' in link or 'youtu.be' in link:
        comments = get_video_comments(link)
    if 'vk.com' in link:
        comments = get_vk_comments(link)
    return comments