addEventListener('DOMContentLoaded', (event) => {

    // Handle drag and drop events

    function handleDrop(e) {
        e.preventDefault();
        var file = e.dataTransfer.files[0];
        uploadFile(file);
    }
    function handleDragOver(e) {
        e.preventDefault();
    }

    var dropzone = document.getElementById('dropzone');
    dropzone.addEventListener('drop', handleDrop);
    dropzone.addEventListener('dragover', handleDragOver);

    // upload the file to the server

    function uploadFile(file) {
        var xhr = new XMLHttpRequest();
        var formData = new FormData();
        formData.append('file', file);
        
        // Get the file extension from the file name
        var extension = file.name.split('.').pop().toLowerCase();
        
        // Check if the extension is in the allowed extensions list
        var allowedExtensions = ['mp3', 'wav', 'aiff', 'aif', 'flac', 'ogg', 'm4a'];
        if (allowedExtensions.indexOf(extension) === -1) {
            console.log('File type not allowed.');
            window.location.href = '/failure'; // load the failure.html page
            return;
        }
        
        // Check if the file size is within the allowed limit (in bytes)
        var maxSize = 30 * 1024 * 1024; // 30 MB
        if (file.size > maxSize) {
            console.log('File size exceeds maximum limit.');
            alert('File size exceeds maximum limit.'); // Pop up an alert message
            return;
        }
        
        // If the extension and file size are allowed, send the file to the server
        xhr.open('POST', '/');
        xhr.onload = function() {
            if (xhr.status === 200) {
                console.log('File uploaded successfully.');
                window.location.href = '/success'; // load the success.html page
            } else {
                console.log('File upload failed.');
            }
        };
        xhr.send(formData);
    }
    
    var dropp = document.querySelector('#dropzone')
    dropp.addEventListener('dragenter', function(){
        
        dropp.style.backgroundColor = '#4CAF50';
        dropp.style.color = 'white';

    })

    dropp.addEventListener('dragleave', function(){
        
        dropp.style.backgroundColor = 'white';
        dropp.style.color = '#4CAF50';

    })    
});
