def test_login_success(client, mocker):

    mock_user = mocker.Mock(
        password="hashed_pw",
        roles=[mocker.Mock(name="hr")],
        get_auth_token=lambda: "dummy_token",
        id=1, name="John Doe", email="test@mail.com"
    )

    # MUST PATCH REAL PATHS
    mocker.patch("application.models.User.query.filter_by",
                 return_value=mocker.Mock(first=lambda: mock_user))

    mocker.patch("flask_security.utils.verify_password", return_value=True)
    mocker.patch("flask_security.login_user", return_value=True)

    res = client.post("/api/login", json={"email":"test@mail.com","password":"123"})
    data = res.get_json()

    assert res.status_code == 200
    assert data["token"] == "dummy_token"
    assert data["user"]["email"] == "test@mail.com"



def test_login_user_not_found(client, mocker):

    mocker.patch("application.models.User.query.filter_by",
                 return_value=mocker.Mock(first=lambda: None))

    res = client.post("/api/login", json={"email":"no@mail.com","password":"1234"})

    assert res.status_code == 404
    assert res.get_json()["error"] == "User not found"



def test_login_invalid_password(client, mocker):

    mock_user = mocker.Mock(password="hashed_pw")

    mocker.patch("application.models.User.query.filter_by",
                 return_value=mocker.Mock(first=lambda: mock_user))

    mocker.patch("flask_security.utils.verify_password", return_value=False)

    res = client.post("/api/login", json={"email":"test@mail.com","password":"wrong"})

    assert res.status_code == 401
    assert res.get_json()["error"] == "Invalid password"



def test_login_missing_payload(client):
    res = client.post("/api/login", json={})
    assert res.status_code == 404  # since no email → user not found

