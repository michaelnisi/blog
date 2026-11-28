## Xcode

### Have Xcode use system git for Swift Package resolution

Xcode's built-in git ignores your git and SSH config. It works without setup, but it breaks with setups that rely on that config, such as multiple GitHub accounts, SSH host aliases or `insteadOf` URL rewrites.

This only affects how Xcode resolves Swift packages. Xcode's Source Control features (commit, push, pull, branches, blame) are unaffected.

Enable it, then quit and relaunch Xcode:

```bash
defaults write com.apple.dt.Xcode IDEPackageSupportUseBuiltinSCM -bool YES
```

Despite the key's name, `YES` means Xcode uses the system git and `~/.ssh/config`. Don't change it to `NO`.

Check or undo the setting:

```bash
defaults read com.apple.dt.Xcode IDEPackageSupportUseBuiltinSCM
defaults delete com.apple.dt.Xcode IDEPackageSupportUseBuiltinSCM
```

For command-line and CI builds, which don't read this setting, pass the flag to `xcodebuild`:

```bash
xcodebuild -scmProvider system
```
