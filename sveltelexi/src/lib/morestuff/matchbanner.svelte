<script lang="ts">
	import './profile.css';
	import type { playedwithitem } from '$lib/morestuff/types';
	// export { Profile , };
	import { pullinfo } from '$lib/remote/data.remote';
	import { page } from '$app/state';
	let { match_id, account_id }: { match_id: number; account_id: number } = $props();
	import { onMount } from 'svelte';
	import { defaultmatch } from './const.svelte';
	import { untrack } from 'svelte';
	import { string } from 'valibot';
	// import Hoverprofile from '$lib/morestuff/hoverprofile.svelte';
	//   import {getsteamurl} from '$lib/morestuff/getstemurl'

	// let {steam64:string,profiledefault = {} as Userdetails} = $props();
	// import { mousePosition } from './store.js';
	// async function copylink(steam64: string) {
	// 	await navigator.clipboard.writeText(`${page.url.origin}/${steam64}`);
	// }
	// let { data, biggestplayedwith }: { data: playedwithitem; biggestplayedwith: number } = $props();
	//   let {steam64, profiledefault = {} as Userdetails, recall = 3600 as number} = $derived(things)
	let skelyymatch = $state(defaultmatch);
	const oldaccountid = untrack(() => account_id);

	skelyymatch['players'][oldaccountid] = skelyymatch['players'][0];
	let loaded: boolean | null = $state(false);
	// let profilestuff: Userdetails}
	// const coords =  mousePosition()
	const data = $derived(
		pullinfo({ queryparam: match_id, querycolumn: 'account_id', querytable: 'matchinfo' })
	);
	onMount(() => {
		Promise.resolve(data)
			.then((result) => {
				Object.assign(skelyymatch, result.data);
				loaded = true;
				// resetpls++;
				// console.log('yipee');
			})
			.catch(() => {
				// Object.assign(skellyresults, { status: 500, loading: false });
				loaded = null;
			});
	});
	let matchfinder: Record<string,string> = {"Normal":"Standard match","StreetBrawl":"Street Brawl","unknown":"unknown"}
</script>

<div
	class={`CitadelMatchHistoryBlockLarge ${((skelyymatch['players'][account_id]?.team ?? 5) == skelyymatch.winning_team && 'win') || ((skelyymatch['players'][account_id]?.team ?? 5) != 5 && 'loss') || 'draw'}`}
>
	<div class="teamStripe"></div>

	<!-- yippee {(skelyymatch["players"][account_id]?.team ?? 5)} -->
	<!-- {(skelyymatch["players"][account_id]?.team ?? 5) == skelyymatch.winning_team && "win" || (skelyymatch["players"][account_id]?.team ?? 5) != 5 && "loss" || "draw"} -->
	<div class="shovestufftorightandleft">
		<div>
			<div>{ skelyymatch.match_mode == "Ranked" &&  "Ranked" ||matchfinder[skelyymatch.game_mode??= "unknown"]}</div>
			<div>{new Date((skelyymatch.unix??=0) * 1000).toLocaleDateString()}</div>
			<!-- <div>{skelyymatch.unix}</div> -->
			<div></div>
		</div>
		<dl-hero-card
		
			show-branding
			hero-id={skelyymatch['players'][account_id].class_id}
			pose={(skelyymatch['players'][account_id].team == skelyymatch.winning_team && 'gloat') ||
				'critical'}
			border-none="true"
			rounded="false"
			background="transparent"
			style="pointer-events: none; width:auto; max-height:100% !important"
		>
		</dl-hero-card>
	</div>
</div>

<!-- 
{#await data}
hippity hoppity you are loading
{:then { data,status }}
YIPPPPEEEEEEEEEEEEEEEEEEEEEEEEEEEE
     {match_id}

{:catch error}
{/await} -->
