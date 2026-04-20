// interactions.js - Handle like/save/hide interactions

document.addEventListener('DOMContentLoaded', function() {
    // Use event delegation for dynamic buttons
    document.addEventListener('click', function(e) {
        const target = e.target;
        const storyId = target.getAttribute('data-id');

        if (!storyId) return;

        if (target.classList.contains('like-btn')) {
            e.preventDefault();
            fetch(`/api/stories/${storyId}/like`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
            })
            .then(response => response.json())
            .then(data => {
                if (data.liked) {
                    target.classList.add('active');
                } else {
                    target.classList.remove('active');
                }
                const countSpan = target.querySelector('.like-count');
                if (countSpan) {
                    countSpan.textContent = data.count;
                }
            })
            .catch(error => console.error('Error:', error));
        }

        else if (target.classList.contains('save-btn')) {
            e.preventDefault();
            fetch(`/api/stories/${storyId}/save`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
            })
            .then(response => response.json())
            .then(data => {
                if (data.saved) {
                    target.classList.add('active');
                    target.innerHTML = '★ Saved';
                } else {
                    target.classList.remove('active');
                    target.innerHTML = '☆ Save';
                }
            })
            .catch(error => console.error('Error:', error));
        }

        else if (target.classList.contains('hide-btn')) {
            e.preventDefault();
            fetch(`/api/stories/${storyId}/hide`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
            })
            .then(response => response.json())
            .then(data => {
                if (data.hidden) {
                    // Hide the story card
                    const card = document.getElementById(`card-${storyId}`);
                    if (card) {
                        card.style.display = 'none';
                    }
                }
            })
            .catch(error => console.error('Error:', error));
        }

        else if (target.classList.contains('delete-btn')) {
            e.preventDefault();
            if (confirm('Are you sure you want to delete this story?')) {
                fetch(`/api/stories/${storyId}`, {
                    method: 'DELETE',
                })
                .then(response => {
                    if (response.ok) {
                        window.location.href = '/manage';
                    } else {
                        alert('Error deleting story');
                    }
                })
                .catch(error => console.error('Error:', error));
            }
        }
    });
});