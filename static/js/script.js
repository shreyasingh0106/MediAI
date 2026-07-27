function togglePassword() {

const password = document.getElementById("password");

if(password.type==="password"){

password.type="text";

}

else{

password.type="password";

}

}
function toggleLoginPassword() {

    const password = document.getElementById("loginPassword");

    if (password.type === "password") {
        password.type = "text";
    } else {
        password.type = "password";
    }

}