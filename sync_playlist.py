import os
import requests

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
            videos.append(item["snippet"]["resourceId"]["videoId"])
        
        if "nextPageToken" in res:
            params["pageToken"] = res["nextPageToken"]
        else:
            break
    return videos

def add_video_to_playlist(access_token, playlist_id, video_id):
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
    res = requests.post(url, headers=headers, json=data)
    return res.status_code in [200, 201]

def main():
    print("アクセストークンを取得中...")
    token = get_access_token()
    
    print("自分のプレイリストの動画一覧を取得中...")
    my_videos = set(get_playlist_items(token, MY_PLAYLIST_ID))
    
    print("公式プレイリストの動画一覧を取得中...")
    source_videos = get_playlist_items(token, SOURCE_PLAYLIST_ID)
    
    # 差分抽出（公式にあり、自分の方にはない動画）
    missing_videos = [vid for vid in source_videos if vid not in my_videos]
    
    # 公式リストが「新しい順」に並んでいる場合は、追加順序を古いものからにするため反転
    missing_videos.reverse() 
    
    if not missing_videos:
        print("追加する新しい動画はありません。")
        return

    print(f"{len(missing_videos)}件の動画を同期します...")
    for vid in missing_videos:
        success = add_video_to_playlist(token, MY_PLAYLIST_ID, vid)
        if success:
            print(f"追加成功: {vid}")
        else:
            print(f"追加失敗: {vid}")

if __name__ == "__main__":
    main()
