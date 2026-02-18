document.addEventListener('DOMContentLoaded', async () => {
  const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
  const url = tab.url;

  // Simple check for supported sites
  if (!url.includes('amazon') && !url.includes('flipkart')) {
    document.body.innerHTML = '<h3>Not a supported product page.</h3>';
    return;
  }

  // Load saved email
  chrome.storage.sync.get(['email'], (result) => {
    if (result.email) {
      document.getElementById('email').value = result.email;
    }
  });

  document.getElementById('track-btn').addEventListener('click', async () => {
    const targetPrice = document.getElementById('target-price').value;
    const email = document.getElementById('email').value;
    const statusDiv = document.getElementById('status');

    if (!targetPrice || !email) {
      statusDiv.textContent = 'Please fill in all fields.';
      statusDiv.className = 'error';
      return;
    }

    // Save email
    chrome.storage.sync.set({ email: email });

    statusDiv.textContent = 'Tracking...';
    statusDiv.className = '';

    try {
      const response = await fetch('http://127.0.0.1:8000/api/track/', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({
          url: url,
          target_price: targetPrice,
          user_email: email
        })
      });

      const data = await response.json();

      if (response.ok) {
        statusDiv.textContent = 'Tracking started successfully!';
      } else {
        statusDiv.textContent = 'Error: ' + JSON.stringify(data);
        statusDiv.className = 'error';
      }
    } catch (error) {
      statusDiv.textContent = 'Network Error: Make sure backend is running.';
      statusDiv.className = 'error';
    }
  });
});
