<?php

namespace App\Http\Controllers;

use App\Models\Photo;
use Illuminate\Http\Request;
use Illuminate\Support\Facades\Storage;

class PhotoController extends Controller
{
    public function index()
    {
        return view('photos.index', ['photos' => Photo::all()]);
    }

    public function create()
    {
        return view('photos.create');
    }

    public function store(Request $request)
    {
        $path = $request->file('image')->store('photos');
        $photo = Photo::create(['title' => $request->input('title'), 'path' => $path]);

        return redirect()->route('photos.show', $photo);
    }

    public function show(Photo $photo)
    {
        return view('photos.show', compact('photo'));
    }

    public function edit(Photo $photo)
    {
        return view('photos.edit', compact('photo'));
    }

    public function update(Request $request, Photo $photo)
    {
        $photo->update(['title' => $request->input('title')]);

        return redirect()->route('photos.show', $photo);
    }

    public function destroy(Photo $photo)
    {
        Storage::delete($photo->path);
        $photo->delete();

        return redirect()->route('photos.index');
    }
}
