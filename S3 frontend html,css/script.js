(() => {
  const cfg = window.APP_CONFIG || {};
  const $ = (id) => document.getElementById(id);

  let currentCustomerId = null;
  let currentAccountId = null;

  const toast = (message) => {
    const el = $("toast");
    el.textContent = message;
    el.classList.add("show");
    setTimeout(() => el.classList.remove("show"), 3500);
  };

  const configured = () =>
    cfg.API_BASE_URL &&
    cfg.COGNITO_DOMAIN &&
    cfg.COGNITO_CLIENT_ID &&
    cfg.COGNITO_REDIRECT_URI;

  const base64url = (bytes) =>
    btoa(String.fromCharCode(...new Uint8Array(bytes)))
      .replace(/\+/g, "-")
      .replace(/\//g, "_")
      .replace(/=+$/g, "");

  const randomString = (length = 64) => {
    const chars =
      "ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789-._~";
    const bytes = crypto.getRandomValues(new Uint8Array(length));
    return Array.from(bytes, b => chars[b % chars.length]).join("");
  };

  const sha256 = async (value) =>
    crypto.subtle.digest("SHA-256", new TextEncoder().encode(value));

  const getToken = () =>
    sessionStorage.getItem("smartbank_access_token");

  const setStatus = (loggedIn) => {
    $("connectionStatus").innerHTML =
      loggedIn ? "<i></i> Authenticated" : "<i></i> Not connected";

    $("connectionStatus").querySelector("i").style.background =
      loggedIn ? "#63d6a1" : "#f0b65f";

    $("loginBtn").classList.toggle("hidden", loggedIn);
    $("logoutBtn").classList.toggle("hidden", !loggedIn);
    $("loginNotice").classList.toggle("hidden", loggedIn);
    $("dashboard").classList.toggle("hidden", !loggedIn);
  };

  async function login() {
    if (!configured()) {
      toast("Please check config.js settings.");
      return;
    }

    const verifier = randomString(64);
    const challenge = base64url(await sha256(verifier));
    const state = randomString(32);

    sessionStorage.setItem("smartbank_pkce_verifier", verifier);
    sessionStorage.setItem("smartbank_oauth_state", state);

    const domain = cfg.COGNITO_DOMAIN.replace(/\/$/, "");
    const url = new URL(domain + "/oauth2/authorize");

    url.search = new URLSearchParams({
      response_type: "code",
      client_id: cfg.COGNITO_CLIENT_ID,
      redirect_uri: cfg.COGNITO_REDIRECT_URI,
      scope: "openid email",
      state,
      code_challenge: challenge,
      code_challenge_method: "S256"
    }).toString();

    location.assign(url.toString());
  }

  async function handleCallback() {
    const params = new URLSearchParams(location.search);
    const code = params.get("code");

    if (!code) return;

    const state = params.get("state");

    if (
      !state ||
      state !== sessionStorage.getItem("smartbank_oauth_state")
    ) {
      toast("Login verification failed. Please login again.");
      return;
    }

    const verifier =
      sessionStorage.getItem("smartbank_pkce_verifier");

    if (!verifier) {
      toast("Login session expired. Please login again.");
      return;
    }

    try {
      const body = new URLSearchParams({
        grant_type: "authorization_code",
        client_id: cfg.COGNITO_CLIENT_ID,
        code,
        redirect_uri: cfg.COGNITO_REDIRECT_URI,
        code_verifier: verifier
      });

      const response = await fetch(
        cfg.COGNITO_DOMAIN.replace(/\/$/, "") + "/oauth2/token",
        {
          method: "POST",
          headers: {
            "Content-Type": "application/x-www-form-urlencoded"
          },
          body
        }
      );

      const data = await response.json();

      if (!response.ok || !data.access_token) {
        throw new Error(
          data.error_description || data.error || "Token exchange failed"
        );
      }

      sessionStorage.setItem(
        "smartbank_access_token",
        data.access_token
      );

      if (data.id_token) {
        sessionStorage.setItem("smartbank_id_token", data.id_token);
      }

      sessionStorage.removeItem("smartbank_pkce_verifier");
      sessionStorage.removeItem("smartbank_oauth_state");

      history.replaceState(
        {},
        document.title,
        cfg.COGNITO_REDIRECT_URI
      );

      setStatus(true);
      toast("Login successful.");

      await loadBalance();

    } catch (err) {
      toast("Login failed: " + err.message);
    }
  }

  function logout() {
    sessionStorage.removeItem("smartbank_access_token");
    sessionStorage.removeItem("smartbank_id_token");
    sessionStorage.removeItem("smartbank_pkce_verifier");
    sessionStorage.removeItem("smartbank_oauth_state");

    currentCustomerId = null;
    currentAccountId = null;

    setStatus(false);

    if (configured()) {
      const url = new URL(
        cfg.COGNITO_DOMAIN.replace(/\/$/, "") + "/logout"
      );

      url.search = new URLSearchParams({
        client_id: cfg.COGNITO_CLIENT_ID,
        logout_uri: cfg.COGNITO_REDIRECT_URI
      }).toString();

      location.assign(url.toString());
    } else {
      toast("Logged out.");
    }
  }

  async function apiRequest(path, options = {}) {
    if (!configured()) {
      throw new Error("Please complete config.js first.");
    }

    const token =
      sessionStorage.getItem("smartbank_id_token") || getToken();

    if (!token) {
      throw new Error("Please login first.");
    }

    const response = await fetch(
      cfg.API_BASE_URL.replace(/\/$/, "") + path,
      {
        ...options,
        headers: {
          "Content-Type": "application/json",
          "Authorization": "Bearer " + token,
          ...(options.headers || {})
        }
      }
    );

    const raw = await response.text();

    let data;
    try {
      data = JSON.parse(raw);
    } catch {
      data = { raw };
    }

    if (data && typeof data.body === "string") {
      try {
        data = JSON.parse(data.body);
      } catch {}
    }

    if (!response.ok || data.success === false) {
      const message =
        data.message || data.error || ("HTTP " + response.status);

      throw new Error(
        typeof message === "string"
          ? message
          : JSON.stringify(message)
      );
    }

    return data;
  }

  async function loadBalance(showActivity = true) {
    try {
      const customerId =
        $("accountId").value.trim() ||
        cfg.DEFAULT_ACCOUNT_ID ||
        "CUST001";

      currentCustomerId = customerId;

      const data = await apiRequest(
        cfg.BALANCE_PATH +
        "?customer_id=" +
        encodeURIComponent(customerId)
      );

      const amount =
        data.balance ??
        data.account_balance ??
        data.available_balance;

      $("balanceValue").textContent =
        amount !== undefined
          ? "₹ " + Number(amount).toLocaleString("en-IN")
          : "Loaded";

      $("balanceMeta").textContent =
        data.message || "Balance received from banking API.";

      currentAccountId = data.account_id || currentAccountId;

      $("accountValue").textContent =
        currentAccountId || customerId;

      if (showActivity) {
        $("activityOutput").textContent =
          JSON.stringify(data, null, 2);
      }

    } catch (err) {
      $("balanceValue").textContent = "₹ —";
      $("balanceMeta").textContent = err.message;

      $("accountValue").textContent =
        currentCustomerId || cfg.DEFAULT_ACCOUNT_ID || "CUST001";
    }
  }

  async function submitTransaction(event) {
    event.preventDefault();

    try {
      const customerId =
        currentCustomerId ||
        $("accountId").value.trim() ||
        cfg.DEFAULT_ACCOUNT_ID ||
        "CUST001";

      const amount = Number($("amount").value);
      const transactionType = $("transactionType").value;
      const locationValue = $("location").value.trim();

      if (
        !customerId ||
        !Number.isFinite(amount) ||
        amount <= 0 ||
        !locationValue
      ) {
        toast("Please enter valid transaction details.");
        return;
      }

      if (!currentAccountId) {
        await loadBalance(false);
      }

      if (!currentAccountId) {
        throw new Error("Bank account ID not found. Refresh balance.");
      }

      const payload = {
        account_id: currentAccountId,
        customer_id: customerId,
        transaction_id: "TXN-" + crypto.randomUUID(),
        idempotency_key: "IDEMP-" + crypto.randomUUID(),
        amount: amount,
        location: locationValue,
        transaction_type: transactionType
      };

      $("resultBox").textContent =
        "Processing transaction securely...";

      const data = await apiRequest(
        cfg.TRANSACTION_PATH,
        {
          method: "POST",
          body: JSON.stringify(payload)
        }
      );

      const status = String(data.status || "").toUpperCase();

      const isHighValue =
        amount >= 50000 ||
        status === "FLAGGED_FOR_REVIEW" ||
        data.fraud_detected === true;

      if (isHighValue) {
        $("resultBox").textContent =
          "🚨 HIGH VALUE FRAUD ALERT!\n" +
          "Transaction flagged for review.\n" +
          (data.message || "") +
          (data.reasons
            ? "\nReasons: " + data.reasons.join(", ")
            : "");

        toast("🚨 HIGH VALUE TRANSACTION ALERT!");
      } else {
        $("resultBox").textContent =
          "✓ " + (data.message || "Transaction successful.");

        toast("Transaction processed successfully.");
      }

      $("activityOutput").textContent =
        JSON.stringify(data, null, 2);

      // Refresh balance without replacing transaction activity output.
      await loadBalance(false);

    } catch (err) {
      $("resultBox").textContent =
        "Request failed: " + err.message;

      $("activityOutput").textContent = err.message;
      toast(err.message);
    }
  }

  $("loginBtn").addEventListener("click", login);
  $("heroLoginBtn").addEventListener("click", login);
  $("logoutBtn").addEventListener("click", logout);
  $("refreshBtn").addEventListener("click", () => loadBalance());
  $("transactionForm").addEventListener("submit", submitTransaction);

  $("accountId").value =
    cfg.DEFAULT_ACCOUNT_ID || "CUST001";

  (async () => {
    setStatus(!!getToken());

    await handleCallback();

    if (getToken()) {
      setStatus(true);
      await loadBalance();
    }
  })();

})();x 