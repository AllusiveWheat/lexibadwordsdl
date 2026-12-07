// https://vike.dev/data

// import type { PageContextServer } from "vike/types";
// import { useConfig } from "vike-react/useConfig";
import type { Userdetails } from '$lib/morestuff/types';
import { API_URL } from '$lib/morestuff/config';
import type { LayoutServerLoad } from './$types';
import { getmatchids,search } from '$lib/remote/data.remote';

export const load: LayoutServerLoad = async ({ params, fetch, url, cookies }) => {
	// console.log("wqdqwd",params.userid)
	// console.log(params)
	// console.log(url.searchParams)

	if (cookies.get('client')) {
		console.log(decodeURIComponent(params.userid))
		return {uid: decodeURIComponent(params.userid), profile: search({name: decodeURIComponent(params.userid),strict:true,querycount:0 }), match_ids:  getmatchids( parseInt(decodeURIComponent(params.userid))), promise: true }
		
	}
		return   {uid: decodeURIComponent(params.userid), profile: await search({name: decodeURIComponent(params.userid),strict:true,querycount:0 }), match_ids:  await getmatchids( parseInt(decodeURIComponent(params.userid))),promise:false}

	
};
