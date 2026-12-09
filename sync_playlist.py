import os
import requests
import re
import time

CLIENT_ID = os.environ['YOUTUBE_CLIENT_ID']
CLIENT_SECRET = os.environ['YOUTUBE_CLIENT_SECRET']
REFRESH_TOKEN = os.environ['YOUTUBE_REFRESH_TOKEN']
SOURCE_PLAYLIST_ID = os.environ['SOURCE_PLAYLIST_ID']
MY_PLAYLIST_ID = os.environ['MY_PLAYLIST_ID']

def get_access_token():
    url = "https://oauth2.googleapis.com/token"
    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "refresh_token": REFRESH_TOKEN,
        "grant_type": "refresh_token"
    }
    res = requests.post(url, data=data).json()
    if "access_token" not in res:
        raise Exception(f"アクセストークンの取得に失敗しました: {res}")
    return res["access_token"]

def get_playlist_items(access_token, playlist_id):
    videos = []
    url = "https://www.googleapis.com/youtube/v3/playlistItems"
    params = {
        "part": "snippet",
        "playlistId": playlist_id,
        "maxResults": 50,
    }
    headers = {"Authorization": f"Bearer {access_token}"}
    
    while True:
        res = requests.get(url, headers=headers, params=params).json()
        if "items" not in res:
            break
        for item in res["items"]:
            videos.append({
                "id": item["snippet"]["resourceId"]["videoId"],
                "title": item["snippet"]["title"]
            })
        
        if "nextPageToken" in res:
            params["pageToken"] = res["nextPageToken"]
        else:
            break
    return videos

def add_video_to_playlist(access_token, playlist_id, video_id, max_retries=3):
    url = "https://www.googleapis.com/youtube/v3/playlistItems?part=snippet"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    data = {
        "snippet": {
            "playlistId": playlist_id,
            "resourceId": {
                "kind": "youtube#video",
                "videoId": video_id
            }
        }
    }

    for attempt in range(1, max_retries + 1):
        res = requests.post(url, headers=headers, json=data)
        if res.status_code in [200, 201]:
            return True, None
        
        # 一時的な競合(409)やサーバーエラー(5xx)なら少し待ってリトライ
        if res.status_code in [409, 500, 502, 503, 504] and attempt < max_retries:
            wait_sec = attempt * 3
            print(f"  一時エラー({res.status_code})のため {wait_sec}秒後に再試行します ({attempt}/{max_retries})...")
            time.sleep(wait_sec)
            continue
        
        # クォータ上限(403)やリトライ上限到達時はエラー内容を返す
        return False, f"HTTP {res.status_code}: {res.text}"

    return False, "リトライ上限に到達しました"

def get_ep_num(title):
    match = re.search(r'第\s*(\d+)\s*(旗|回)', title)
    if match:
        return int(match.group(1))
    return 99999

def main():
    print("アクセストークンを取得中...")
    token = get_access_token()
    
    print("自分のプレイリストの動画一覧を取得中...")
    my_videos = get_playlist_items(token, MY_PLAYLIST_ID)
    my_video_ids = set(v["id"] for v in my_videos)
    
    print("公式プレイリストの動画一覧を取得中...")
    source_videos = get_playlist_items(token, SOURCE_PLAYLIST_ID)
    
    missing_videos = [v for v in source_videos if v["id"] not in my_video_ids]
    
    if not missing_videos:
        print("追加する新しい動画はありません。")
        return

    missing_videos.sort(key=lambda x: get_ep_num(x["title"]))
    
    print(f"{len(missing_videos)}件の動画を同期します...")
    for v in missing_videos:
        success, error_msg = add_video_to_playlist(token, MY_PLAYLIST_ID, v["id"])
        if success:
            print(f"追加成功: {v['title']}")
            # 連続リクエストによる一時エラー防止のため1秒待機
            time.sleep(1)
        else:
            print(f"追加失敗: {v['title']}")
            print(f"  詳細: {error_msg}")
            print("順番ズレを防ぐため、ここで同期処理を中断します。")
            break

if __name__ == "__main__":
    main()import os
import requests
import re
import time

CLIENT_ID = os.environ['YOUTUBE_CLIENT_ID']
CLIENT_SECRET = os.environ['YOUTUBE_CLIENT_SECRET']
REFRESH_TOKEN = os.environ['YOUTUBE_REFRESH_TOKEN']
SOURCE_PLAYLIST_ID = os.environ['SOURCE_PLAYLIST_ID']
MY_PLAYLIST_ID = os.environ['MY_PLAYLIST_ID']

def get_access_token():
    url = "https://oauth2.googleapis.com/token"
    data = {
        "client_id": CLIENT_ID,
        "client_secret": CLIENT_SECRET,
        "refresh_token": REFRESH_TOKEN,
        "grant_type": "refresh_token"
    }
    res = requests.post(url, data=data).json()
    if "access_token" not in res:
        raise Exception(f"アクセストークンの取得に失敗しました: {res}")
    return res["access_token"]

def get_playlist_items(access_token, playlist_id):
    videos = []
    url = "https://www.googleapis.com/youtube/v3/playlistItems"
    params = {
        "part": "snippet",
        "playlistId": playlist_id,
        "maxResults": 50,
    }
    headers = {"Authorization": f"Bearer {access_token}"}
    
    while True:
        res = requests.get(url, headers=headers, params=params).json()
        if "items" not in res:
            break
        for item in res["items"]:
            videos.append({
                "id": item["snippet"]["resourceId"]["videoId"],
                "title": item["snippet"]["title"]
            })
        
        if "nextPageToken" in res:
            params["pageToken"] = res["nextPageToken"]
        else:
            break
    return videos

def add_video_to_playlist(access_token, playlist_id, video_id, max_retries=3):
    url = "https://www.googleapis.com/youtube/v3/playlistItems?part=snippet"
    headers = {
        "Authorization": f"Bearer {access_token}",
        "Content-Type": "application/json"
    }
    data = {
        "snippet": {
            "playlistId": playlist_id,
            "resourceId": {
                "kind": "youtube#video",
                "videoId": video_id
            }
        }
    }

    for attempt in range(1, max_retries + 1):
        res = requests.post(url, headers=headers, json=data)
        if res.status_code in [200, 201]:
            return True, None
        
        # 一時的な競合(409)やサーバーエラー(5xx)なら少し待ってリトライ
        if res.status_code in [409, 500, 502, 503, 504] and attempt < max_retries:
            wait_sec = attempt * 3
            print(f"  一時エラー({res.status_code})のため {wait_sec}秒後に再試行します ({attempt}/{max_retries})...")
            time.sleep(wait_sec)
            continue
        
        # クォータ上限(403)やリトライ上限到達時はエラー内容を返す
        return False, f"HTTP {res.status_code}: {res.text}"

    return False, "リトライ上限に到達しました"

def get_ep_num(title):
    match = re.search(r'第\s*(\d+)\s*(旗|回)', title)
    if match:
        return int(match.group(1))
    return 99999

def main():
    print("アクセストークンを取得中...")
    token = get_access_token()
    
    print("自分のプレイリストの動画一覧を取得中...")
    my_videos = get_playlist_items(token, MY_PLAYLIST_ID)
    my_video_ids = set(v["id"] for v in my_videos)
    
    print("公式プレイリストの動画一覧を取得中...")
    source_videos = get_playlist_items(token, SOURCE_PLAYLIST_ID)
    
    missing_videos = [v for v in source_videos if v["id"] not in my_video_ids]
    
    if not missing_videos:
        print("追加する新しい動画はありません。")
        return

    missing_videos.sort(key=lambda x: get_ep_num(x["title"]))
    
    print(f"{len(missing_videos)}件の動画を同期します...")
    for v in missing_videos:
        success, error_msg = add_video_to_playlist(token, MY_PLAYLIST_ID, v["id"])
        if success:
            print(f"追加成功: {v['title']}")
            # 連続リクエストによる一時エラー防止のため1秒待機
            time.sleep(1)
        else:
            print(f"追加失敗: {v['title']}")
            print(f"  詳細: {error_msg}")
            print("順番ズレを防ぐため、ここで同期処理を中断します。")
            break

if __name__ == "__main__":
    main()
