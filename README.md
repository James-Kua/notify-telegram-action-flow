# Notify Telegram Action

A GitHub Action to send Telegram notifications for build success or failure.

The action retries network errors, rate limits and Telegram server errors. If Telegram rejects the message formatting, it resends the message as plain text. If every attempt fails, the step fails.

Steps inside an action cannot see the result of the job's earlier steps, so pass `status: ${{ job.status }}`.

## Inputs

| Name              | Required | Description                                                                   |
| ----------------- | -------- | ----------------------------------------------------------------------------- |
| `workflow_name`   | ✅ Yes    | The workflow name that will be shown to have passed/failed                    |
| `to`              | ✅ Yes    | Telegram chat ID (the recipient’s chat ID)                                    |
| `token`           | ✅ Yes    | Telegram bot token (from BotFather)                                           |
| `changed_files`   | ❌ No     | A custom list of changed files to include in the message                      |
| `message_format`  | ❌ No     | Message format for Telegram (markdown or html). Defaults to `markdown`        |
| `disable_preview` | ❌ No     | Disable web page preview (true/false). Defaults to `true`                     |
| `timezone`        | ❌ No     | Timezone for the datetime (e.g. Asia/Singapore). Defaults to `Asia/Singapore` |
| `status`          | ✅ Yes    | Job result to report. Pass `${{ job.status }}`                                |

## Example Usage

```yaml
  if: ${{ !cancelled() }}
  uses: james-kua/notify-telegram-action-flow@main
  with:
    status: ${{ job.status }}
    workflow_name: ${{ github.workflow }}
    to: ${{ secrets.TELEGRAM_TO }}
    token: ${{ secrets.TELEGRAM_TOKEN }}
    changed_files: ${{ steps.changed-files.outputs.all_changed_files }}
    message_format: markdown
    disable_preview: true
    timezone: 'Asia/Singapore'
```


Sample telegram message

```
✅ Build storybook passed!

⏰ 30 Mar 2025, 04:38PM [Sunday]

📂 Branch: main
🔢 Run: #26
🔖 Commit: `0aa0963`

👤 Triggered by: James-Kua

🧑‍💻 Commit message:
Use new workflow (#26)

🗂 Changed files:
.github/workflows/ci.yml   .github/workflows/storybook.yml

🎯 Repository: James-Kua/RedditLite

🔎 Run details: https://github.com/James-Kua/RedditLite/actions/runs/123456789
👍 See changes: https://github.com/James-Kua/RedditLite/commit/0aa096308fefacf86cdf6a0e83416c9f6d3abf01
```
