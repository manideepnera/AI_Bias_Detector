/**
 * Main JavaScript file for the AI Bias Detector application
 */

document.addEventListener('DOMContentLoaded', function() {
    // Initialize tooltips
    const tooltips = document.querySelectorAll('[data-bs-toggle="tooltip"]');
    if (tooltips.length > 0) {
        [...tooltips].map(tooltip => new bootstrap.Tooltip(tooltip));
    }
    
    // Initialize popovers
    const popovers = document.querySelectorAll('[data-bs-toggle="popover"]');
    if (popovers.length > 0) {
        [...popovers].map(popover => new bootstrap.Popover(popover));
    }
    
    // Add dynamic text counter for text area if it exists
    const textArea = document.getElementById('text');
    if (textArea) {
        const counter = document.createElement('div');
        counter.className = 'text-muted small mt-1';
        counter.innerHTML = `${textArea.value.length} characters`;
        
        textArea.parentNode.insertBefore(counter, textArea.nextSibling);
        
        textArea.addEventListener('input', function() {
            counter.innerHTML = `${textArea.value.length} characters`;
        });
        
        // Add example text button if it doesn't exist yet
        if (!document.getElementById('example-btn')) {
            const exampleBtn = document.createElement('button');
            exampleBtn.id = 'example-btn';
            exampleBtn.type = 'button';
            exampleBtn.className = 'btn btn-sm btn-outline-secondary mt-2';
            exampleBtn.innerHTML = 'Load Example Text';
            exampleBtn.addEventListener('click', function() {
                textArea.value = getSampleText();
                counter.innerHTML = `${textArea.value.length} characters`;
            });
            
            counter.parentNode.insertBefore(exampleBtn, counter.nextSibling);
        }
    }
    
    // Add smooth scrolling for all links that point to an ID
    document.querySelectorAll('a[href^="#"]').forEach(anchor => {
        anchor.addEventListener('click', function(e) {
            e.preventDefault();
            
            const targetId = this.getAttribute('href');
            if (targetId === '#') return;
            
            const targetElement = document.querySelector(targetId);
            if (targetElement) {
                targetElement.scrollIntoView({
                    behavior: 'smooth',
                    block: 'start'
                });
            }
        });
    });
});

// Function to provide a sample text for testing
function getSampleText() {
    return `Artificial intelligence has revolutionized the way we work. He has created numerous opportunities for businesses to automate tasks that were previously done manually. Every businessman should consider investing in AI technologies to stay ahead of the competition. While the initial investment may be significant, the long-term benefits far outweigh the costs, making it a wise business decision for those who can afford it. Female employees might find it challenging to adapt to these technologies at first, but with proper training, they can also benefit from these advancements.`;
}
