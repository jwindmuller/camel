const frames = document.querySelectorAll('iframe');
frames.forEach((frame) => { 
    const div = document.createElement('div');
    div.className = 'youtube-video-container';
    frame.insertAdjacentElement('beforebegin', div);
    div.append(frame);
});