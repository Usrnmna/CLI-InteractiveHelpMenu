# Linux Zsh 5.9+ interactive widget. Run only in the shell that owns ZLE.
[[ -o interactive && -o zle ]] || return 0
typeset -g _CLI_HELP_ZSH_ROOT=${${(%):-%x}:A:h:h}

_cli_help_zle_widget() {
    setopt localoptions noxtrace
    if [[ ! -o multibyte ]]; then
        zle -M 'interactive-help: enable MULTIBYTE for character cursor offsets'
        return 0
    fi
    emulate -L zsh
    # With MULTIOS the pipeline and /dev/null would be concatenated on
    # stdin instead of handing the original read end exclusively to fd 3.
    unsetopt multios
    local python_command=${CLI_HELP_PYTHON:-python3} reply point line
    local -a fields
    if [[ $BUFFER == *$'\0'* ]]; then
        zle -M 'interactive-help: use UTF-8 multibyte input without NUL characters'
        return 0
    fi
    # Zsh preserves NULs but strips trailing line feeds in command substitution.
    # Append a private field only on success so every helper byte is validated.
    # Transfer the input once on fd 3. Keep the request out of exec arguments
    # and the initial environment, including stale legacy widget variables.
    if ! reply=$(
        unset CLI_HELP_LINE CLI_HELP_POINT || exit 1
        builtin printf '%s\0%s\0' "$CURSOR" "$BUFFER" |
            PYTHONCOERCECLOCALE=0 PYTHONUTF8=0 \
            command "$python_command" "$_CLI_HELP_ZSH_ROOT/cli_help/main.py" --zsh --request-fd 3 3<&0 </dev/null || exit 1
        builtin printf 'ok\0'
    ); then
        zle -M 'interactive-help: no edit. Check the command, cursor and --doctor.'
        return 0
    fi
    if [[ $reply != $'ok\0' ]]; then
        fields=("${(@0)reply}")
        point=$fields[1]
        line=$fields[2]
        if (( $#fields != 4 )) || [[ $fields[3] != ok || -n $fields[4] || $point != <-> || ${#point} -gt 12 ||
            -z $line || $line == *[$'\r\n']* ]] || (( point > ${#line} )); then
            zle -M 'interactive-help: invalid edit response'
            return 0
        fi
        BUFFER=$line
        CURSOR=$point
    fi
    zle redisplay
}

# Bind a single Alt+letter in the active insertion map. Preserve the standard
# Alt-H run-help widget, refuse custom bindings, and never evaluate bindkey output.
cli_help_bind() {
    emulate -L zsh
    local letter=${CLI_HELP_ZSH_KEY-h} map current prior key
    if [[ $letter != [a-zA-Z] ]]; then
        print -u2 'interactive-help: CLI_HELP_ZSH_KEY must be one ASCII letter'
        return 1
    fi
    map=$(bindkey -lL main)
    case $map in
        'bindkey -A emacs main') map=emacs ;;
        'bindkey -A viins main') map=viins ;;
        *) print -u2 'interactive-help: select the emacs or viins keymap first'; return 1 ;;
    esac
    key=$'\e'$letter
    current=$(bindkey -M "$map" "$key") || return 1
    prior=${current#* }
    if [[ -n $_CLI_HELP_ZSH_MAP ]]; then
        [[ $_CLI_HELP_ZSH_MAP == "$map" && $_CLI_HELP_ZSH_KEY == "$key" && $prior == cli-interactive-help ]] && return 0
        print -u2 'interactive-help: run cli_help_unbind before rebinding'
        return 1
    fi
    if [[ $prior != undefined-key && ! ( $letter == h && $prior == run-help ) ]]; then
        print -u2 'interactive-help: key already bound. Choose another CLI_HELP_ZSH_KEY.'
        return 1
    fi
    if [[ -n ${widgets[cli-interactive-help]-} && ${widgets[cli-interactive-help]} != user:_cli_help_zle_widget ]]; then
        print -u2 'interactive-help: widget name already registered'
        return 1
    fi
    zle -N cli-interactive-help _cli_help_zle_widget || return 1
    bindkey -M "$map" "$key" cli-interactive-help || return 1
    typeset -g _CLI_HELP_ZSH_MAP=$map _CLI_HELP_ZSH_KEY=$key _CLI_HELP_ZSH_PRIOR=$prior
}

# A later binding by the user or a plugin always wins.
cli_help_unbind() {
    emulate -L zsh
    [[ -n $_CLI_HELP_ZSH_MAP ]] || return 0
    local current=$(bindkey -M "$_CLI_HELP_ZSH_MAP" "$_CLI_HELP_ZSH_KEY")
    if [[ ${current#* } == cli-interactive-help ]]; then
        bindkey -M "$_CLI_HELP_ZSH_MAP" "$_CLI_HELP_ZSH_KEY" "$_CLI_HELP_ZSH_PRIOR" || return 1
    fi
    unset _CLI_HELP_ZSH_MAP _CLI_HELP_ZSH_KEY _CLI_HELP_ZSH_PRIOR
}

cli_help_bind
