import requests
import pandas as pd
import argparse
from decouple import config
from ..constants import MAX_SIZE

def get_vk_comments(vk_link):
    if 'wall' in vk_link:
        content_type = 'wall'
        splitter = 'wall'
        content_param = 'post_id'
    if 'video' in vk_link:
        content_type = 'video'
        splitter = 'video'
        content_param = 'video_id'
    if 'photo' in vk_link:
        content_type = 'photos'
        splitter = 'photo'
        content_param = 'photo_id'
    if 'clip' in vk_link:
        content_type = 'video'
        splitter = 'clip'
        content_param = 'video_id'
    owner_id = vk_link.split(splitter)[-1].split("_")[0]
    content_id = vk_link.split(splitter)[-1].split("_", 1)[-1].split('%2F')[0]
    url = f"https://api.vk.com/method/{content_type}.getComments"

    offset = 0
    all_comments = []

    while True & offset < MAX_SIZE:
        response = requests.get(url,
            params={'access_token': config('VK_ACCESS_TOKEN'),
                    'v': '5.199',
                    'owner_id': owner_id,
                    content_param: content_id,
                    'offset': offset,
                    'count': 100})
        data = response.json().get('response', {}).get('items', [])

        if not data:
            break

        comments_text = [comment['text'] for comment in data]
        all_comments.extend(comments_text)
        offset += 100
    data_frame_comments = pd.DataFrame({'Comment': all_comments})

    return data_frame_comments

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='VK Parser')
    parser.add_argument('--url', required=True, help='VK Content Link')

    args = parser.parse_args()
    vk_url = args.url

    get_vk_comments(vk_url)