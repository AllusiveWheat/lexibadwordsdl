export type Userdetails = {
    currentusername: string
    nonowords: Array<Badmessage>
    avatar: string
    frame?: string
    steam64: string
    playedwith: Array<playedwithitem>
    biggestplayedwith: number
    totalplayedwith: number
    badwords: number
    logs: number
    aliases: Array<string>
    stats: Array<string>
    mostrecentmatchtimestamp: number

};

export type Aliases = Array<Alias>

export type Alias = {
    name: string
    firstseen: number
    lastseen: number
    firstlog: number
    lastlog: number
}

export type Badmessage = {
    matchid: number
    message: string
    timestamp: number
    name: string
    index?: number
    team?: string,
    original?: boolean
    classes?: Array<classstat>
    
}

export type classstat = {
    class: string
    time: number
}

export type ProfileResponse = {
    avatar: string | null
    badwords: number
    currentusername: string
    frame: string | null
    mostrecentmatchtimestamp: number
    stats: {
        aliases: string
        badwords: string
        logs: string
    }
    steam64: string
}

export type BadWordsResponse = {
    nonowords: Array<Badmessage>
}

export type playedwithitem = {
    commonmatches: number
    currentusername: string
    avatar: string | null
    frame: string | null
    backupusername?: string
    steam64: string

}

export type PlayedWithResponse = {
    playedwith: Array<playedwithitem>
    biggestplayedwith: number
    totalplayedwith: number
}


export type Playerdeadlock = {
    account_id: number
    personaname: string
    avatar?: string
    match_count?: number
    profileurl?: string
    uid?: number | null
    player_slot?: number | null
    team?: number | null
    lobby_team?: number | null
    class?: string | null
    class_id?: number | null
    kills?: number | null
    deaths?: number | null
    assists?: number | null
}

export type matchdata = {
    duration_s: number | null
    game_mode: string | null
    match_mode: string | null
    players: Record<string, Playerdeadlock>
    teams: Record<number,{
        team: number
        lobby_team: number
        player_count: number
        kills: number | null
        deaths: number | null
        assists: number | null
        score: number | null
        souls: number | null
    }>
    unix: number | null
    winning_team: number | null
}

export type Stats = Record<string,number>
