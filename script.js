document.querySelector('form').addEventListener('submit', async (e) => {
  e.preventDefault(); // Prevent page reload

  const firstName = document.getElementById('firstName').value;
  const lastName = document.getElementById('lastName').value;
  const email = document.getElementById('email').value;
  const password = document.getElementById('password').value;
  const confirmPassword = document.getElementById('confirmPassword').value;

  // Basic client-side validation
  if (password !== confirmPassword) {
    alert('Passwords do not match!');
    return;
  }

  // Send data to backend
  try {
    const response = await fetch('http://localhost:3000/signup', { 
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ firstName, lastName, email, password }),
    });

    const result = await response.json();
    if (response.ok) {
      // Sign-up successful: Redirect to another HTML page
      // Change 'dashboard.html' to your desired page (e.g., 'login.html' or 'welcome.html')
      window.location.href = 'login.html';
    } else {
      alert('Error: ' + result.message);
    }
  } catch (error) {
    console.error('Error:', error);
    alert('Something went wrong. Try again.');
  }
});