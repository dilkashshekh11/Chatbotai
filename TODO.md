# API Key Fix Progress

1. [✅] User: Invalidate old key at https://platform.openai.com/api-keys
2. [✅] Update requirements.txt (add python-dotenv)
3. [✅] Update test_api.py (dotenv + os.getenv)
4. [✅] Create .env template
5. [✅] Create .gitignore
6. [ ] Git: orphan newmain, add ., commit \"Fix secrets: use env vars\"
7. [ ] git branch -D main; git branch -m main; git push -f origin main
8. [ ] Test: python test_api.py (after user adds new key to .env)
9. [ ] Update this TODO (all done)
