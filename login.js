document.getElementById('loginForm').addEventListener('submit', async (e) => {
  e.preventDefault(); // Prevent page reload

  const email = document.getElementById('email').value;
  const password = document.getElementById('password').value;

  // Basic client-side validation (optional, but good practice)
  if (!email || !password) {
    alert('Please fill in all fields.');
    return;
  }

  // Send data to backend
  try {
    console.log('Sending login request...'); // Debug log
    const response = await fetch(' http://localhost:3000/login', { 
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ email, password }),
    });

    console.log('Response status:', response.status); // Debug log
    const result = await response.json();
    console.log('Response body:', result); // Debug log

    if (response.ok) {
      window.location.href = 'Minor.html'; 
    } else {
      alert('Error: ' + (result.message || 'Unknown error'));
    }
  } catch (error) {
    console.error('Fetch error:', error); 
    alert('Network error: Something went wrong. Check console for details.');
  }
});
