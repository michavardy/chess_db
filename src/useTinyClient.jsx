const host = window.location.hostname;
// for testing
const API_BASE_URL = `http://${host}:8000/chess-db`; 
// for production
//const API_BASE_URL = `https://${host}/chess-db`; 

export default function useTinyClient(){

  
  async function fetchSecretHash(email, password){
    const response = await fetch(API_BASE_URL + '/secret',{
        method: 'GET',
    })
    const data = await response.json()
    localStorage.setItem('secretHash', data.SECRET_WORD_HASH);
    return data.SECRET_WORD_HASH
  };

  async function test(email, password) {
   
    const response = await fetch(API_BASE_URL, {
        method: 'GET',
        headers: {
            'Content-Type': 'application/json',
            'authorization': `basic ${btoa(email + ":" + password)}`,  // Include the token in the Authorization header
            'dt': new Date().toISOString(),
          },
    });
    const headers = response.headers
    let data = await response.json();
    localStorage.setItem('session_token', headers.token);
    console.log(data)
}


  return{
    fetchSecretHash,
    test
  }

}