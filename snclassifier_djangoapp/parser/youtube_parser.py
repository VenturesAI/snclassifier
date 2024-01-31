from googleapiclient.discovery import build
import pandas as pd
from decouple import config
import argparse

class InvalidYoutubeLinkError(Exception):
    def __str__(self):
        return 'Invalid YouTube link format'

class DisabledVideoCommentsError(Exception):
    def __str__(self):
        return 'This video has disabled comments'

class VideoIsNotFoundError(Exception):
    def __str__(self):
        return 'The video with this Id couldn\'t be found'

class VideoWithoutCommentsError(Exception):
    def __str__(self):
        return 'This video doesn\'t have comments'

def get_video_comments(youtube_link, max_comments=100):
    # Extract the video ID from the YouTube link
    if 'youtube.com' in youtube_link:
        # Link for Web version
        video_id = youtube_link.split('=')[-1]
    elif 'youtu.be' in youtube_link:
        # Link for Mibile version
        video_id = youtube_link.split('/')[-1].split('?')[0]
    else:
        # Other links
        raise InvalidYoutubeLinkError

    API_KEY = config('API_KEY')

    # Initialize the YouTube Data API
    youtube = build('youtube', 'v3', developerKey = API_KEY)

    # Request video comments
    comments = []
    nextPageToken = None
    while len(comments) < max_comments:
        try:
            response = youtube.commentThreads().list(
                part = 'snippet',
                videoId = video_id,
                textFormat = 'plainText',
                pageToken = nextPageToken
            ).execute()

            if nextPageToken == None and len(response['items']) == 0:
                raise VideoWithoutCommentsError

            for item in response['items']:
                comment = item['snippet']['topLevelComment']['snippet']['textDisplay']
                comments.append(comment)
            nextPageToken = response.get('nextPageToken')
            if not nextPageToken:
                break

        except VideoWithoutCommentsError:
            raise

        except Exception as e:
            if str(e).__contains__('has disabled comments'):
                raise DisabledVideoCommentsError
            if str(e).__contains__('could not be found'):
                raise VideoIsNotFoundError

    comments = pd.DataFrame({'Comment': comments})
    return comments

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description='VK Parser')
    parser.add_argument('--url', required=True, help='VK Content Link')

    args = parser.parse_args()
    vk_url = args.url

    get_video_comments(vk_url)