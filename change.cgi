#! /usr/local/bin/perl

# ---------------------------------------------------------
#
#              戦国掲示板 v1.31.0000
#
#      (C) Kats Sakuma, 2002-, All Rights Reserved.
#
#	Program name: change.cgi
#	Description:
#		登録内容変更処理のためのプログラム
#
# ---------------------------------------------------------
#	Update Date		App Version		Description
#	-- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- -- --
#	2002/05/05		1.00.0000		新規作成
#	2002/06/10		1.00.1000		ログ消失バグの修正
#	2002/09/22		1.02.0000		所属変更時、戦力が半減するよう
#									ルール変更
#
# ---------------------------------------------------------

# --- --- --- Perl バージョン要求
require 5.004;

# --- --- --- ライブラリパス
use lib 'lib';

# --- --- --- インクルード
require 'cgi-lib.pl';
require 'setting.pl';
require 'userreg.pl';
require 'filerw.pl';
require 'logrw.pl';
require 'cookie.pl';
require 'message.pl';

# --- --- --- メインルーチン

# フォームデータの取得
&ReadParse(*inpt);				# chrn1, chrn2, chrimg, ciurl, lord, armtype, policy, target

# メソッドチェック
if( $ENV{'REQUEST_METHOD'} ne 'POST' ){
	# POST（フォームからの入力）でない場合
	&ShowError(104, 'index.cgi');
}

# セッションクッキー読み取り・チェック
$ref = &ReadSessionCookie;
%cookie = %$ref;
@usrdat = &ReadRecord('dat/users.cgi', '1', $cookie{'UserName'});
if($#usrdat < 0){
	# 該当なし
	&ShowError(501, 'index.cgi');
}elsif($usrdat[2] ne $cookie{'EncdPass'}){
	# パスワード不一致
	&ShowError(502, 'index.cgi');
}

# 重複登録チェック
@chkdat = ($usrdat[1], $inpt{'chrn1'}, $inpt{'chrn2'});
$chkdp = &CheckDupli(\@chkdat, 0);
if( $chkdp > 0 ){
	# 重複あり
	&ShowError(300 + $chkdp, 'index.cgi');
}

# データチェック
if($inpt{'chrimg'} eq '0'){
	# オリジナル画像の場合
	unless($inpt{'ciurl'} =~ m@^http\://.+/.+(\.jpg|\.jpeg|\.png|\.gif)$@){
		# URLチェック
		&ShowError(106, 'index.cgi');
	}
	$img = $inpt{'ciurl'};
	$imgurl = $img;
}else{
	$img = $inpt{'chrimg'};
	$imgurl = sprintf("images\/prt_%02d\.gif", $img);
}

# データ取得
@chrdat = &ReadRecord('dat/chr.cgi', '0', $usrdat[3]);
@ldat = &ReadRecord('dat/chr.cgi', '0', $inpt{'lord'});

# データ更新・更新チェック
@newdat = @chrdat;
$newdat[4] = $inpt{'chrn1'};
$newdat[5] = $inpt{'chrn2'};
if(($newdat[4] ne $chrdat[4]) || ($newdat[5] ne $chrdat[5])){
	# 名前を変更
	$sysmsg .= "<em>$chrdat[4]$chrdat[5]<\/em>は<em>$newdat[4]$newdat[5]<\/em>に改名しました。<br>";
}
$newdat[6] = $img;
if($newdat[2] < 6){
	$newdat[7] = $inpt{'lord'};
	if($newdat[7] ne $chrdat[7]){
		# 所属を変更
		@oldlord = &ReadRecord('dat/chr.cgi', '0', $chrdat[7]);
		$sysmsg .= "<em>$chrdat[4]$chrdat[5]<\/em>は<em>$oldlord[4]$oldlord[5]<\/em>のもとを去り、<em>$ldat[4]$ldat[5]<\/em>に仕官しました。<br>";
		# 戦力半減
		if($chrdat[2] > 3){
			for($i=12; $i<15; $i++){
				$newdat[$i] = $chrdat[$i] / 2;
			}
		}
	}
}
$newdat[8] = $inpt{'armtype'};
$newdat[9] = $inpt{'policy'};
$newdat[10] = $inpt{'target'};

# 変更実行
&RenewRecord('dat/chr.cgi', '0', $usrdat[3], '', \@newdat);

# システムメッセージ出力
if($sysmsg ne ''){
	@sysmsg = ('','0','1','',time(),'','','','',$sysmsg);
	&WriteLog(\@sysmsg);
}

# 表示データ編集
@atp = ('---','歩兵','騎馬','鉄砲');
@plc = ('---','領国開発','軍備増強','他家攻撃');
if($chrdat[2] == 6){
	@trg = &ReadRecord('dat/chr.cgi', '0', $newdat[10]);
	$trgnm = $trg[4] . $trg[5];
}else{
	$trgnm = '---';
}

# 完了画面出力
$title = '登録内容変更完了';
$mssg = <<"__MESSAGE__";
<p>下記の内容で登録内容を変更しました。</p>
<table width="550" border="0" cellspacing="0" cellpadding="5" class="form">
	<tr>
		<td width="150">お名前</td>
		<td width="400">$cookie{'UserName'}</td>
	</tr>
	<tr>
		<td width="150">武将名</td>
		<td width="400">$inpt{'chrn1'}&nbsp;$inpt{'chrn2'}
		</td>
	</tr>
	<tr>
		<td width="150" valign="top">武将イメージ</td>
		<td width="400">
			<img src="$imgurl" width="100" height="100">
		</td>
	</tr>
	<tr>
		<td width="150">所属大名</td>
		<td width="400">$ldat[4]$ldat[5]
		</td>
	</tr>
	<tr>
		<td width="150">重点兵科</td>
		<td width="400">$atp[$newdat[8]]
		</td>
	</tr>
	<tr>
		<td width="150">重点政策</td>
		<td width="400">$plc[$newdat[9]]
		</td>
	</tr>
	<tr>
		<td width="150">攻撃対象</td>
		<td width="400">$trgnm
		</td>
	</tr>
</table>
__MESSAGE__

&ShowMessage($title, $mssg, 'index.cgi');

exit;

