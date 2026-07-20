/**
 * MegaStore Client-side Interactions
 */

document.addEventListener('DOMContentLoaded', () => {
    // 1. Mobile Navigation Toggle
    const menuToggle = document.querySelector('.mobile-menu-toggle');
    const mainNav = document.querySelector('.main-nav');
    
    if (menuToggle && mainNav) {
        menuToggle.addEventListener('click', () => {
            mainNav.classList.toggle('active');
            
            // Toggle icon representation
            const icon = menuToggle.querySelector('i');
            if (icon.classList.contains('fa-bars')) {
                icon.classList.remove('fa-bars');
                icon.classList.add('fa-xmark');
            } else {
                icon.classList.remove('fa-xmark');
                icon.classList.add('fa-bars');
            }
        });
    }

    // 2. Auto-Dismiss Flash Messages
    const flashMessages = document.querySelectorAll('.flash-message');
    flashMessages.forEach((message) => {
        // Set timer to fade out and remove
        setTimeout(() => {
            message.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
            message.style.opacity = '0';
            message.style.transform = 'translateY(-10px)';
            
            setTimeout(() => {
                message.remove();
            }, 500);
        }, 5000); // 5 seconds
    });

    // 3. File Input Helper (Display Selected Filename)
    const fileInput = document.querySelector('input[type="file"]');
    const fileUploadInfo = document.querySelector('.file-upload-info span');
    
    if (fileInput && fileUploadInfo) {
        fileInput.addEventListener('change', (e) => {
            const fileName = e.target.files[0]?.name;
            if (fileName) {
                fileUploadInfo.textContent = `Archivo seleccionado: ${fileName}`;
                fileUploadInfo.style.color = 'var(--accent-purple)';
                fileUploadInfo.style.fontWeight = '600';
            }
        });
    }
});
