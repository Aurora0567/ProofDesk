# Z.AI Connectivity Check

## Run Time

- Run time: `2026-06-08T18:25:17+08:00`
- `ZAI_API_KEY` is set: `True`
- Key length: `32`
- Key mask: `sk-u****e116`
- Model tested: `glm-5.1`

## Endpoints Tested

- General endpoint without trailing slash normalization input
- General endpoint with trailing slash normalization input
- Coding endpoint without trailing slash normalization input
- Coding endpoint with trailing slash normalization input
- No `/v1` path was appended in this script

## Endpoint Results

- `https://api.z.ai/api/paas/v4/chat/completions` -> `401`
- `https://api.z.ai/api/paas/v4/chat/completions` -> `401`
- `https://api.z.ai/api/coding/paas/v4/chat/completions` -> `401`
- `https://api.z.ai/api/coding/paas/v4/chat/completions` -> `401`

## Detailed Results

| Test Name | Full URL | Model | HTTP Status | Result | Safe Error Summary |
| --- | --- | --- | --- | --- | --- |
| general_endpoint | `https://api.z.ai/api/paas/v4/chat/completions` | `glm-5.1` | `401` | `FAIL` | Authentication failed: check API key validity, account permissions, or endpoint-key mismatch. |
| general_endpoint_trailing_slash | `https://api.z.ai/api/paas/v4/chat/completions` | `glm-5.1` | `401` | `FAIL` | Authentication failed: check API key validity, account permissions, or endpoint-key mismatch. |
| coding_endpoint | `https://api.z.ai/api/coding/paas/v4/chat/completions` | `glm-5.1` | `401` | `FAIL` | Authentication failed: check API key validity, account permissions, or endpoint-key mismatch. |
| coding_endpoint_trailing_slash | `https://api.z.ai/api/coding/paas/v4/chat/completions` | `glm-5.1` | `401` | `FAIL` | Authentication failed: check API key validity, account permissions, or endpoint-key mismatch. |

## Conclusion

All tested endpoints returned 401 Unauthorized. The request format is reaching the server, but authentication or permissions are failing.

## Suggested Next Steps

- Recreate a fresh API key in the Z.AI Open Platform.
- Confirm whether your account has general API permission, Coding Plan permission, or both.
- Confirm whether the correct endpoint is the general endpoint or the coding endpoint for your account.
- Re-copy the API key to ensure there is no trailing whitespace or newline.
- Contact Z.AI support or hackathon track staff to confirm account-side permissions if 401 continues.

## Security Note

- This script did not save the API key to any project file.
- The full Authorization header was never printed.
- The connectivity check did not modify `demo/current/` or any on-chain proof artifact.
