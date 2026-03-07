function setThemeMode(themeClass) {
    document.body.className = themeClass;
    localStorage.setItem('themeMode', themeClass);
}

function setContentMode(modeVal) {
    localStorage.setItem('contentMode', modeVal);
}

document.addEventListener('DOMContentLoaded', () => {
    const savedTheme = localStorage.getItem('themeMode');
    if (savedTheme) {
        document.body.className = savedTheme;
    }
    
    const savedContent = localStorage.getItem('contentMode');
    if (savedContent) {
        const select = document.getElementById('contentModeSelect');
        if (select) {
            select.value = savedContent;
        }
    }
});

function addToList(subjectId) {
    fetch('/api/add-to-list/' + subjectId, {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        }
    })
    .then(response => response.json())
    .then(data => {
        alert(data.message);
    })
    .catch(error => {
        console.error('Error:', error);
        alert('Failed to add to list.');
    });
}
