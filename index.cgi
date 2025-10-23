#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: index.cgi
#	Description:
#		メイン処理・掲示板表示のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/04/26		1.00.0000		新規作成
#	2002/09/18		1.01.0000		統一メッセージの日付が
#									1970年1月1日になってしまう
#									バグの修正
#	2002/09/26		1.10.0000		1. エンディングのFlashムービー表示を追加
#									2. NPC武将レス機能の追加
#	2002/10/12		1.11.0000		1. 投稿の名前の色を読みやすい色にするよう修正
#									2. 戦略進行時の処理ロックを追加
#	2002/11/06		1.11.1000		返信のタイトルが化けるバグの修正
#	2002/11/23		1.20.0000		武将名にユーザ名を併記する機能を追加
#	2003/02/25		1.30.0000		1. NPC大名自動レスの文例を追加
#									2. 投稿表示の幅が単語禁則処理によって伸びる不具合を修正
#	2004/04/01		1.31.0000		アクセス制限機能の追加
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード
require 'cgi-lib.pl';
require 'setting.pl';
require 'filerw.pl';
require 'datarw.pl';
require 'gameprg.pl';
require 'logrw.pl';
require 'message.pl';
require 'cookie.pl';
require 'time.pl';
require 'acclock.pl';

# --- --- --- メインルーチン

# フォームデータの取得
&ReadParse(*inpt);				# repto, mode, un, em, hp, title, cont, clr, page

# アクセス制限チェック
&AccLockCheck;

# 戦略進行ロック
open TACTLOCK, "tactics.lok" or die "File Open Error:$!";
eval{ flock TACTLOCK, 2; };

# 戦略進行チェック
@prg = &GetProgressCount();

# 戦略進行実行
if( $prg[0] ne '' ){
	foreach $prgtime (@prg){
		$log = &ProceedTactics();
		# ログの書き込み
		if( $log ne '' ){
			@logdat = ('','0','1','',$prgtime,'','','','',$log);
			&WriteLog(\@logdat);
		}
		# ゲーム終了チェック
		$gover = &CheckGameover;
		if($gover ne ''){
			$endingmsg = "<p><em>$goverが全国を統一しました。<\/em><br><span class=\"sm\">ゲームデータは初期化され、最初からのスタートとなります。<\/span><\/p><p align=\"center\"><input type=\"button\" value=\"エンディングムービーを見る\" class=\"btn\" onClick=\"JavaScript:window.open(\'ending.html\',\'\',\'status=0,menubar=0,location=0,width=310,height=250,resizable=0\')\;\" target=\"_self\">&nbsp;<a href=\"http:\/\/www.macromedia.com\/jp\/shockwave\/download\/index.cgi\?P1_Prod_Version=ShockwaveFlash\" target=\"_blank\"><img src=\"images\/macromedia.gif\" border=\"0\" align=\"absmiddle\" alt=\"Get Macromedia Flash Player\!\"><\/a><\/p>";
			@logdat = ('','0','1','',$prgtime + 1,'','','','',$endingmsg);
			&WriteLog(\@logdat);
			&InitGameData;
			last;
		}
	}
}

# 出奔チェック
&CheckDropout;

# 最終参照日時の更新
@dat = (time());
&WriteFile('dat/game.cgi', \@dat);

# 戦略進行ロック解除
close TACTLOCK;

# 投稿処理
if( $inpt{'mode'} eq 'write' ){
	# 二重投稿・連続投稿チェック
	$check = &CheckIllegal(\%inpt);
	if( $check ){
		&ShowError(100 + $check, 'index.cgi');
	}
	# メソッドチェック
	if( $ENV{'REQUEST_METHOD'} ne 'POST' ){
		# POST（フォームからの入力）でない場合
		&ShowError(104, 'index.cgi');
	}
	# 投稿データチェック
	$check = &CheckPostData(\%inpt);
	if( $check ){
		&ShowError(104 + $check, 'index.cgi');
	}
	# ユーザ進行処理
	$usrmsg = &ProceedUser($inpt{'un'});

	# Cookie書き込み
	%cookie = ('Name' => $inpt{'un'},
				'Email' => $inpt{'em'},
				'URL' => $inpt{'hp'},
				'Color' => $inpt{'clr'});
	&WriteCookie(\%cookie);

	# ログ書き込み
	if( $inpt{'repto'} ne '' ){
		# 返信の場合
		@logdat = ($inpt{'repto'},'','0',$inpt{'un'},time(),$inpt{'em'},$inpt{'hp'},&EditContent($inpt{'title'}),$inpt{'clr'},&EditContent($inpt{'cont'}) . $usrmsg, $ENV{'REMOTE_ADDR'});
		# NPC武将レスチェック
		$npctalk = (int(rand(10)) + 1 == 7);
	}else{
		# 新規レスの場合
		@logdat = ('','0','0',$inpt{'un'},time(),$inpt{'em'},$inpt{'hp'},&EditContent($inpt{'title'}),$inpt{'clr'},&EditContent($inpt{'cont'}) . $usrmsg, $ENV{'REMOTE_ADDR'});
	}
	if( $inpt{'clr'} eq 'default' ){ $logdat[8] = ''; }
	&WriteLog(\@logdat);

	if($npctalk){
		# 発言者選択・データ取得
		@npclist = &QueryRecord('dat/chr.cgi','1','0');
		$npcline = $npclist[int(rand($#npclist + 1))];
		@npcdat = split("\t", $npcline);
		# 内容作成
		@npctcont = (
		"左様、まったくもって$inpt{'un'}殿の申\される通りでござる。",
		"なるほど、そう来たか・・・。",
		"そのような戯言、天が許しても<ruby><rb>某<\/rb><rp>【<\/rp><rt>それがし<\/rt><rp>】<\/rp><\/ruby>が許さぬ。",
		"$inpt{'un'}殿はまこと面白いことを申\されるのう。",
		"それはいかがなものかな、$inpt{'un'}殿。",
		"あ、いや、相すまぬ。聞き漏らしておった。<br>いま何と申\されたかな？",
		"むむ、いつの間にそのようなことに・・・。<br>かくなる上は・・・",
		"しばし待たれよ。<br>その件については家臣どもと合議のうえでお答えいたす。",
		"さすがは$inpt{'un'}殿でござるな。<br>天晴れな大将ぶりでござる。",
		"うむ、$inpt{'un'}殿の申\されること、ようわかり申\した。<br>しからばこれにて御免。",
		"なんと、左様でござったか・・・。<br>迂闊であった、そのようなことも知らずにおったとは・・・。",
		"おお、$inpt{'un'}殿、かたじけない。<br>よいことを教えていただいた。恩に着ますぞ。",
		"いや、まさか左様なことはあるまい。",
		"実にくだらぬ。<br>そのようなこと、どうでもよいではないか。",
		"ところで$inpt{'un'}殿はこれからいかがなさるおつもりか？",
		"それはいかなる意味でござるか？<br>返答次第によっては容赦いたさぬ。",
		"されど、そうとばかりも言ってはおられぬのではないか？",
		"そのような嘘に騙される<ruby><rb>某<\/rb><rp>【<\/rp><rt>それがし<\/rt><rp>】<\/rp><\/ruby>ではないわ。",
		"やれやれ、$inpt{'un'}殿もご苦労が絶えぬようでござるのう。",
		"$inpt{'un'}殿はまことにそれでよいとお思いか？",
		"その話、確かでござるか？",
		"ははは、そう来なくては$inpt{'un'}殿ではないのう。",
		"いや、これはまこと愉快じゃ。",
		"ほう・・・。<br>$inpt{'un'}殿らしからぬ物言いでござるのう。",
		"$inpt{'un'}殿、<ruby><rb>某<\/rb><rp>【<\/rp><rt>それがし<\/rt><rp>】<\/rp><\/ruby>に喧嘩を売るおつもりか？！",
		"ううむ、それは<ruby><rb>某<\/rb><rp>【<\/rp><rt>それがし<\/rt><rp>】<\/rp><\/ruby>にもようわからぬ。",
		"<ruby><rb>某<\/rb><rp>【<\/rp><rt>それがし<\/rt><rp>】<\/rp><\/ruby>もこのところ何かと疲れておるので、その話はまたいずれということでよろしいか？",
		"その話は聞き飽きた。<br>もうたくさんでござる。",
		"将たるもの、その程度で騒いでおってはならぬ。",
		"よかろう。<br>$inpt{'un'}殿の好きになさるがよい。"
		);
		$imgpath = sprintf("images\/prt_%02d\.gif", $npcdat[6]);
		$talkcont = "<img src=\"$imgpath\" width=\"100\" height=\"100\" border=\"0\" alt=\"$npcdat[4]$npcdat[5]\" style=\"float:left\">" . $npctcont[int(rand($#npctcont + 1))];
		# ユーザ進行処理
		$npctmsg = &ProceedUser("NPC\t$npcdat[0]");
		# ログ作成＆書き込み
		@logdat = ($inpt{'repto'},'','0','<em>' . $npcdat[4] . $npcdat[5] . '</em>',time() + 5,'','',&EditContent($inpt{'title'}),'#309030',$talkcont . $npctmsg);
		&WriteLog(\@logdat);
	}

	# ユーザ最終投稿日時更新
	$tm = time();
	&RenewRecord('dat/users.cgi', '1', $inpt{'un'}, '4', \$tm);

	# リダイレクト
	print "Location: index.cgi\n\n";
	exit;
}

# Cookie読み取り
$ref = &ReadCookie;
%cookie = %$ref;

# パラメータ設定
if($inpt{'repto'} ne ''){
	# 返信タイトル
	@resrec = &ReadRecord('dat/log.cgi', '0', $inpt{'repto'});
	$retitle = 'Re:' . &RevContent($resrec[7]);
	# 見出し文字列
	$boxhead = "「\[$resrec[0]\]$resrec[7]」への返信";
}else{
	$boxhead = '投稿';
}

# 色選択肢
%colors = ('default' => '&nbsp;',
			'#000000' => '黒',
			'#CC0000' => '赤',
			'#00CC00' => '緑',
			'#0000CC' => '青',
			'#FFCC00' => '黄色',
			'#990099' => '紫',
			'#009999' => '水色',
			'#800000' => '茶色',
			'#000080' => '紺色',
			'#808080' => '灰色',
			'#FF8099' => 'ピンク',
			'#FF8030' => 'オレンジ');
%nmclrs = ('default' => '',
			'#000000' => '#FFFFFF',
			'#CC0000' => '#FFFFFF',
			'#00CC00' => '',
			'#0000CC' => '#FFFFFF',
			'#FFCC00' => '',
			'#990099' => '#FFFFFF',
			'#009999' => '',
			'#800000' => '#FFFFFF',
			'#000080' => '#FFFFFF',
			'#808080' => '#FFFFFF',
			'#FF8099' => '',
			'#FF8030' => '');
@clrary = ('default' , '#000000', '#CC0000', '#00CC00', '#0000CC', '#FFCC00', '#990099',
			'#009999', '#800000', '#000080', '#808080', '#FF8099', '#FF8030');

# 表示処理
# 表示 01 --- --- ---
print <<"__HTML01__";
Content-Type: text/html

<!DOCTYPE HTML PUBLIC "-//W3C//DTD HTML 4.01 Transitional//EN">
<html>
<head>
<META http-equiv="Content-Type" content="text/html; charset=Shift_JIS">
<META http-equiv="Content-Script-Type" content="JavaScript1.1">
<META http-equiv="Content-Style-Type" content="text/css">
<script language="JavaScript">
<!--
if(navigator.appName == 'Netscape' ){
	document.write('<link rel="STYLESHEET" href="sengoku_ns.css">');
}else{
	document.write('<link rel="STYLESHEET" href="sengoku.css">');
}

function CheckA( frm ){

	if( frm.un.value == '' ){
		alert('お名前を入力してください');
		return false;
	}else if( frm.pw.value == '' ){
		alert('パスワードを入力してください');
		return false;
	}else{
		return true;
	}
}

function CheckB( frm ){

	if( frm.un.value == '' ){
		alert('お名前を入力してください');
		return false;
	}else if( frm.title.value == '' ){
		alert('タイトルを入力してください');
		return false;
	}else if( frm.cont.value == '' ){
		alert('内容を入力してください');
		return false;
	}else{
		return true;
	}
}

function GetAgent(){

	var ver = navigator.appVersion;
	var verint;

	if(ver.indexOf('MSIE') > 0){
		var idx1 = ver.indexOf('MSIE') + 5;
		var idx2 = ver.indexOf(';', idx1);
		verint = ver.substr(ver.indexOf('MSIE') + 5, idx2 - idx1);
	}else{
		verint = ver.substr(0, ver.indexOf(' '));
	}

	var ret = navigator.appName + ' ' + verint;
	return ret;
}

function GoPage( pg ){

	window.location.href = 'index.cgi?page=' + pg;

}

function OpenSubWindow( ){

	var rurl = 'map.cgi';
	var rwin = window.open( rurl,'refwin','toolbar=0,location=0,derectories=0,status=0,menubar=0,scrollbars=1,resizable=1,width=750,height=500' );
}

//-->
</script>
<title>戦国掲示板</title>
</head>
<body>

<div align="center">
<table width="1000" border="0" cellpadding="10" cellspacing="0">
	<tr>
		<td width="500" bgcolor="#FFFFFF" valign="top">
		<!-- 左ペイン 解説 //-->
			<div align="center"><img src="images/title.gif" alt="戦国掲示板"></div>
			<div>
				<p>戦国掲示板へようこそ。</p>
				<p>この掲示板では参加者は足軽からスタートして、書き込みで実力を貯えて出世、大名として独立し、天下統一を目指します。</p>
				<p>しかし実在の戦国武将を含め、多くのライバルが待ち構\えています。</p>
				<p>はたしてあなたはこの戦国乱世を統一できるでしょうか？</p>
			</div>
			<div>
				<span class="sm">
					<p>Internet Explorer5.0以上/Netscape 6.0以上/Opera(JP) 6.0以上を推奨します。</p>
					<p>また、JavaScriptとCookieが有効になっていないと正常に動作しません。</p>
					<p>あなたのブラウザは <b><script language="JavaScript">document.write(GetAgent());</script></b> です。</p>
				</span>
			</div>
			<div align="center">[<a href="$S_linkurl">$S_linkstr</a>]</div>
			<div>
				<p><em>はじめに説明を読んで参加登録をしてください。</em>
				<ul>
					<li><a href="howto.html">遊び方・使い方の説明を読む</a>
					<li><a href="ruledetail.html">ゲームルールの詳細説明を読む</a>
					<li><a href="join.cgi">参加登録</a>
				</ul>
				</p>
			</div>
			<div>
			<!-- 登録変更フォーム //-->
				<form method="POST" action="config.cgi" onSubmit="return CheckA(this)">
				<p>
				<em>登録内容の変更</em>
					<table width="270" cellpadding="0" cellspacing="5">
						<tr>
							<td rowspan="3" width="20">&nbsp;</td>
							<td width="80">お名前</td>
							<td width="170"><input type="text" name="un" value="$cookie{'Name'}" size="20" maxlength="20"></td>
						</tr>
						<tr>
							<td width="80">パスワード</td>
							<td width="170"><input type="password" name="pw" size="12" maxlength="8"></td>
						</tr>
						<tr>
							<td width="80">&nbsp;</td>
							<td width="170"><input type="submit" class="btn" value="変更フォームへ"></td>
						</tr>
					</table>
				</p>
				</form>
			</div>
			<div>
			<!-- 投稿フォーム //-->
				<form method="POST" action="index.cgi" onSubmit="return CheckB(this)">
				<p>
				<input type="hidden" name="repto" value="$inpt{'repto'}">
				<input type="hidden" name="mode" value="write">
				<em>$boxhead</em>　　<span class="sm">※赤枠は必須項目です</span>
					<table width="450" cellpadding="5" cellspacing="0" border="0" class="form">
						<tr>
							<td width="100">お名前</td>
							<td width="350"><input type="text" class="rd" name="un" value="$cookie{'Name'}" size="20" maxlength="20"></td>
						</tr>
						<tr>
							<td width="100">メール</td>
							<td width="350"><input type="text" name="em" value="$cookie{'Email'}" size="30" maxlength="50"></td>
						</tr>
						<tr>
							<td width="100">HP</td>
							<td width="350"><input type="text" name="hp" value="$cookie{'URL'}" size="50" maxlength="240"></td>
						</tr>
						<tr>
							<td width="100">タイトル</td>
							<td width="350"><input type="text" class="rd" name="title" value="$retitle" size="40" maxlength="80"></td>
						</tr>
						<tr>
							<td width="100"  valign="top">内容</td>
							<td width="350"><textarea class="rd" name="cont" cols="50" rows="6"></textarea></td>
						</tr>
						<tr>
							<td width="100"  valign="top">文字と枠の色</td>
							<td width="350">
							<select name="clr">
__HTML01__
# --- --- --- 表示 01 ここまで

# 色選択肢表示
foreach $key (@clrary){
	if( $cookie{'Color'} eq $key ){
		$selclr = ' selected';
	}else{
		$selclr = '';
	}
	print "\t\t\t\t\t\t\t\t<option value=\"$key\"$selclr>$colors{$key}\n";
}

# 表示 02 --- --- ---
print <<'__HTML02__';
							</select>
							</td>
						</tr>
						<tr>
							<td width="100">&nbsp;</td>
							<td width="350"><input type="submit" class="btn" value="書き込みいたす">
							<input type="reset" class="btn" value="取消いたす">
							</td>
						</tr>
					</table>
				</p>
				</form>
			</div>
			<hr>
			<div align="center">
			<!-- レス一覧 //-->
__HTML02__
# --- --- --- 表示 02 ここまで

# レス取得
@resdat = &ReadLog($inpt{'page'});

# レス表示ループ
foreach $res (@resdat){
	# 配列化
	@rd = split("\t", $res);
	# データ編集
	$tm = &FormatTime($rd[4]);
	$em = ($rd[5] eq '')?'':'<a href="mailto:' . $rd[5] . '">メール</a>';
	$hp = ($rd[6] eq '')?'':'<a href="' . $rd[6] . '" target="_blank">HP</a>';
	$nmc = $nmclrs{$rd[8]};

	if(time()  < $rd[4] + ($S_newspan * 24 * 3600)){
		# 新着表示期間内
		$newmk = '<img src="images/new.gif">';
	}else{
		$newmk = '';
	}

	if( $rd[2] == 0 ){
		# システムメッセージでない場合
		# 表示 03 --- --- ---
		print <<"__HTML03__";
				<table width="450" class="res" cellpadding="5" cellspacing="0" style="border-color: $rd[8]">
					<tr>
						<td colspan="2" width="250">[$rd[0]]<em>$rd[7]</em>
						</td>
						<td width="200" align="right"><span class="sm">$tm</span>$newmk
						</td>
					</tr>
					<tr>
						<td colspan="2" width="250" bgcolor="$rd[8]" style="color:$nmc">$rd[3]
						</td>
						<td width="200" align="right" bgcolor="$rd[8]" style="color:$nmc">
						$em　　
						$hp
						</td>
					</tr>
					<tr>
						<td colspan="3" width="450" style="color:$rd[8]; word-break:break-all;">$rd[9]
						</div>
						</td>
					</tr>
					<tr>
						<td colspan="3" width="450" align="right">
							<input type="button" class="btn" value="返信" onClick="location.href='index.cgi?repto=$rd[0]'">
						</td>
					</tr>
__HTML03__
		# --- --- --- 表示 03 ここまで

		# 返信レス取得
		@children = &QueryRecord('dat/log.cgi', '0', $rd[0]);

		# 返信表示ループ
		foreach $child (@children){
			# 配列化
			@cd = split("\t", $child);
			# 親レスは除外
			if( $cd[1] == 0 ){ next; }
			# データ編集
			$ctm = &FormatTime($cd[4]);
			$cem = ($cd[5] eq '')?'':'<a href="mailto:' . $cd[5] . '">メール</a>';
			$chp = ($cd[6] eq '')?'':'<a href="' . $cd[6] . '" target="_blank">HP</a>';
			$cnmc = $nmclrs{$cd[8]};

			if(time()  < $cd[4] + ($S_newspan * 24 * 3600)){
				# 新着表示期間内
				$newmk = '<img src="images/new.gif">';
			}else{
				$newmk = '';
			}

			# 表示 04 --- --- ---
			print <<"__HTML04__";
					<tr>
						<td width="50" rowspan="3">&nbsp;</td>
						<td width="200"><em>$cd[7]</em>
						</td>
						<td width="200" align="right"><span class="sm">$ctm</span>$newmk
						</td>
					</tr>
					<tr>
						<td width="250" bgcolor="$cd[8]" style="color:$cnmc">$cd[3]
						</td>
						<td width="200" align="right" bgcolor="$cd[8]" style="color:$cnmc">
						$cem　　
						$chp
						</td>
					</tr>
					<tr>
						<td colspan="2" width="400" style="color:$cd[8]; word-break:break-all;">$cd[9]
						</td>
					</tr>
__HTML04__
		# --- --- --- 表示 04 ここまで
		}
		print "\t\t\t\t<\/table><br>\n";

	}else{
		# システムメッセージの場合
		# 表示 05 --- --- ---
		print <<"__HTML05__";
				<table width="450" class="res" cellpadding="5" cellspacing="0" style="border-color: #99FF99">
					<tr>
						<td colspan="2" width="250">&nbsp;
						</td>
						<td width="200" align="right"><span class="sm">$tm</span>
						</td>
					</tr>
					<tr>
						<td colspan="3" width="450" style="word-break:break-all;">$rd[9]
						</td>
					</tr>
				</table><br>
__HTML05__
		# --- --- --- 表示 05 ここまで
	}
}

# ページ判定
# 指定なしの場合、1ページ
if( $inpt{'page'} eq '' ){
	$page = 1;
}else{
	$page = $inpt{'page'};
}
# 1ページの場合「前」は無効
if( $page == 1 ){
	$dsabf = ' disabled';
}else{
	$dsabf = '';
}
# 全レス数取得
@all = &QueryRecord('dat/log.cgi', '1', '0');
$allcnt = $#all + 1;
# 全ページ数
$maxpage = int($allcnt / $S_resperpage) + (($allcnt % $S_resperpage > 0)?1:0);
if($maxpage == 0){ $maxpage = 1; }
# 最終ページの場合「次」は無効
if( $page == $maxpage ){
	$dsabn = ' disabled';
}else{
	$dsabn = '';
}
# 前・次ページ
$next = $page + 1;
$back = $page - 1;

# 表示 06 --- --- ---
print <<"__HTML06__";
			</div>
			<div align="center">
				<p>Page $page/$maxpage</p>
				<input type="button" class="btn" value="前のページ" onClick="GoPage($back);"$dsabf>
				<input type="button" class="btn" value="次のページ" onClick="GoPage($next);"$dsabn>
			</div>
			<div align="right">
				<form method="POST" action="ment.cgi">
				<input name="pw" type="password" size="10" maxlength="8">
				<input type="submit" class="btn" value="管理">
				</form>
			</div>
		</td>
		<td width="500" bgcolor="#FFFFCC" align="center" valign="top">
		<!-- 右ペイン 武将一覧 //-->
			<div align="center">[<a href="JavaScript:OpenSubWindow()">勢力分布図を開く</a>]</div>
__HTML06__
# --- --- --- 表示 06 ここまで

# 大名データ取得
@lorddat = &ListLords;

# ユーザ情報取得
@usrlist = &ReadFile('dat/users.cgi');
foreach $usr (@usrlist){
	chomp $usr;
	@tmp = split("\t", $usr);
	$users{$tmp[3]} = $tmp[1];
}

# 大名表示ループ
foreach $lord (@lorddat){
	# 配列化
	@ld = split("\t", $lord);
	# データ編集
	$pwr = int(&CalcPower($ld[0]));
	$lndlst = &ListLands($ld[11]);
	$wlt = &CalcWealth($ld[0]);
	if( $ld[6] =~ /http\:\/\// ){
		$img = $ld[6];
	}else{
		$img = sprintf("images\/prt_%02d\.gif", $ld[6]);
	}
	$frc_p = int($ld[12]);
	$frc_h = int($ld[13]);
	$frc_g = int($ld[14]);
	$usnam = ($users{$ld[0]} eq '')?'':'&nbsp;<font style="color:#808080;font-size:10pt">[' . $users{$ld[0]} . ']</font>';

# 表示 07 --- --- ---
print <<"__HTML07__";
			<table width="420" class="stat" cellpadding="5" cellspacing="0">
				<tr>
					<td colspan="2" align="center" bgcolor="#CCFFFF"><em>$ld[4]家</em>　　<span class="sm">戦力：$pwr</span></td>
				</tr>
				<tr>
					<td width="110" rowspan="4" valign="top"><img src="$img" width="100" height="100" alt="$ld[4]$ld[5]">
					</td>
					<td>【大名】$ld[4]$ld[5]$usnam</td>
				</tr>
				<tr>
					<td>領国：$lndlst</td>
				</tr>
				<tr>
					<td>石高：$wlt万石</td>
				</tr>
				<tr>
					<td><img src="images/aric_01.gif">：$frc_p　<img src="images/aric_02.gif">：$frc_h　<img src="images/aric_03.gif">：$frc_g</td>
				</tr>
__HTML07__
	# --- --- --- 表示 07 ここまで

	# 配下武将一覧の取得
	@chrs = &ListCharacters($ld[0]);
	# 全配下武将ループ
	foreach $chr (@chrs){
		# 配列化
		@chd = split("\t", $chr);
		# データ編集
		if( $chd[6] =~ /http\:\/\// ){
			$img = $chd[6];
		}else{
			$img = sprintf("images\/prt_%02d\.gif", $chd[6]);
		}
		$usnam = ($users{$chd[0]} eq '')?'':'&nbsp;<font style="color:#808080;font-size:10pt">[' . $users{$chd[0]} . ']</font>';

		# 表示 08 --- --- ---
		print <<"__HTML08__";
				<tr>
					<td width="110" rowspan="4" valign="top"><img src="$img" width="100" height="100" alt="$chd[4]$chd[5]">
					</td>
					<td>【$clsname[$chd[2]]】$chd[4]$chd[5]$usnam</td>
				</tr>
				<tr>
					<td>実力：$chd[3]</td>
				</tr>
				<tr>
					<td>&nbsp;</td>
				</tr>
				<tr>
__HTML08__
		# --- --- --- 表示 08 ここまで
		if( $chd[2] > 3 ){
			# 部将以上は部隊数表示
			$frc_p = int($chd[12]);
			$frc_h = int($chd[13]);
			$frc_g = int($chd[14]);
			print "\t\t\t\t\t<td><img src=\"images\/aric_01.gif\">：$frc_p　<img src=\"images\/aric_02.gif\">：$frc_h　<img src=\"images\/aric_03.gif\">：$frc_g<\/td>\n";
		}else{
			print "\t\t\t\t\t<td>&nbsp;<\/td>\n";
		}
		print "\t\t\t\t<\/tr>\n";
	}
	print "\t\t\t<\/table><br>\n";
}

# 表示 09 --- --- ---
print <<"__HTML09__";
		</td>
	</tr>
</table>
</div>
<hr>
<address><p>戦国掲示板 Feudal BBS ver.1.31 &copy;
<a href="mailto:aroha\@kats.cx">Kats Sakuma</a>, 2002-</p>
<a href="http://aroha.kats.cx/" target="_blank">
<img src="images/banner.gif" width="200" height="40" alt="あろはわーくす"></a>
</address>

</body>
</html>
__HTML09__
# --- --- --- 表示 09 ここまで

exit;

