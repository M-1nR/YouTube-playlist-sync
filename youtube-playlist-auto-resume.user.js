// ==UserScript==
// @name         YouTube Playlist Auto Resume
// @namespace    http://tampermonkey.net/
// @version      1.1
// @description  指定した再生リストの再生位置を自動記録し、専用URLから続きを再生する
// @match        https://www.youtube.com/*
// @grant        GM_setValue
// @grant        GM_getValue
// @grant        GM_registerMenuCommand
// ==/UserScript==

(function() {
    'use strict';

    const ID_KEY = 'yt_resume_target_playlist_id';

    // Tampermonkeyのアイコンメニューから対象プレイリストIDを設定
    GM_registerMenuCommand('対象プレイリストIDを設定', () => {
        const currentId = GM_getValue(ID_KEY, '');
        const input = prompt('対象にする再生リストID（list= 以降の文字列）を入力してください:', currentId);
        if (input !== null) {
            GM_setValue(ID_KEY, input.trim());
            alert('保存しました。ページを再読み込みすると反映されます。');
        }
    });

    const targetPlaylistId = GM_getValue(ID_KEY, '');
    if (!targetPlaylistId) return;

    const STORAGE_KEY = 'yt_resume_' + targetPlaylistId;

    // 1. 専用ブックマーク（&resume=1）で開かれたら前回の位置へリダイレクト
    function checkResumeRedirect() {
        const url = new URL(location.href);
        if (url.searchParams.get('list') === targetPlaylistId && url.searchParams.get('resume') === '1') {
            const saved = GM_getValue(STORAGE_KEY, null);
            if (saved && saved.videoId) {
                const resumeUrl = `https://www.youtube.com/watch?v=${saved.videoId}&list=${targetPlaylistId}&t=${saved.time}s`;
                location.replace(resumeUrl);
            } else {
                url.searchParams.delete('resume');
                location.replace(url.toString());
            }
        }
    }

    // 2. 対象リストの再生中なら5秒ごとに現在位置を自動保存
    setInterval(() => {
        const url = new URL(location.href);
        if (url.pathname === '/watch' && url.searchParams.get('list') === targetPlaylistId) {
            const videoId = url.searchParams.get('v');
            const video = document.querySelector('video');
            if (videoId && video && !video.paused && video.currentTime > 0) {
                GM_setValue(STORAGE_KEY, {
                    videoId: videoId,
                    time: Math.floor(video.currentTime),
                    updatedAt: Date.now()
                });
            }
        }
    }, 5000);

    checkResumeRedirect();
    window.addEventListener('yt-navigate-finish', checkResumeRedirect);
})();
