document.addEventListener('DOMContentLoaded', () => {
    const feed = document.getElementById('feed');
    const modal = document.getElementById('modal');
    const openModal = document.getElementById('openModal');
    const closeModal = document.getElementById('closeModal');
    const submitBtn = document.getElementById('submitBtn');
    const input = document.getElementById('confessionInput');

    // Fetch Confessions
    const loadConfessions = async () => {
        const res = await fetch('/api/confessions');
        const data = await res.json();
        feed.innerHTML = data.map(post => `
            <div class="card">
                <div class="card-header">
                    <span class="avatar">🤐</span>
                    <span class="username">Anonymous</span>
                </div>
                <div class="content">${post.message}</div>
                <div class="card-footer">
                    <button class="heart-btn" onclick="likePost(${post.id}, this)">
                        <i class="fa-regular fa-heart"></i>
                    </button>
                    <div style="font-size: 0.8rem; margin-top: 5px;">
                        <strong>${post.likes} likes</strong> • ${post.created_at}
                    </div>
                </div>
            </div>
        `).join('');
    };

    window.likePost = async (id, btn) => {
        const res = await fetch(`/api/like/${id}`, { method: 'POST' });
        const data = await res.json();
        btn.classList.add('liked');
        btn.innerHTML = '<i class="fa-solid fa-heart"></i>';
        loadConfessions(); // Refresh count
    };

    submitBtn.onclick = async () => {
        const message = input.value;
        const res = await fetch('/api/confessions', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message })
        });
        if (res.ok) {
            input.value = '';
            modal.style.display = 'none';
            loadConfessions();
        } else {
            alert("Error: Message too short or contains filtered words.");
        }
    };

    openModal.onclick = () => modal.style.display = 'block';
    closeModal.onclick = () => modal.style.display = 'none';
    loadConfessions();
});