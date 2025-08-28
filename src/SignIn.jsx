import React, { useState } from "react";
import useTinyClient from './useTinyClient'
export default function SignIn(props) {
    const [email, setEmail] = useState("");
    const [password, setPassword] = useState("")
    const {fetchSecretHash, test} = useTinyClient()

    async function handleSignIn(){
        //const secrethash = await fetchSecretHash(email, password)
        test(email, password)
        //console.log("secret hash not for production" + secrethash)
    }

    return(
        <div className="flex items-center justify-center h-screen bg-gray-100">
        <div className="bg-white shadow-md rounded p-8 max-w-md w-full">
          <h2 className="text-2xl font-semibold text-center mb-6">Sign In</h2>
          <label className="block text-sm font-medium text-gray-700 mb-2">
            Email:
            <input
              type="text"
              className="mt-1 p-2 w-full border rounded-md bg-gray-200"
              placeholder="Enter your email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
            />
          </label>
          <label className="block text-sm font-medium text-gray-700 mb-4">
            Password:
            <input
              type="password"
              className="mt-1 p-2 w-full border rounded-md bg-gray-200"
              placeholder="Enter your password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
            />
          </label>
          <div className="flex">
          <button
            type="button"
            className="bg-blue-500 text-white py-2 px-4 rounded-md hover:bg-blue-600 focus:outline-none focus:ring focus:border-blue-300 block mx-auto"
            onClick={handleSignIn}
          >
            Sign In
          </button>
          <button
            type="button"
            className="bg-blue-500 text-white py-2 px-4 rounded-md hover:bg-blue-600 focus:outline-none focus:ring focus:border-blue-300 block mx-auto"
          >
            New User
          </button>
          </div>
        </div>
        </div>
    )
}